# Decisions

Append-only. Deviations from the brief and choices it leaves open, each with why and who decided.

## 1. 2026-11-20 — Folder layout and vendored kit (agent)

- All Systems Operational's layout (`audio/ timing/ assets/ blender/ remotion/ renders/ review/ edit/ log/ archive/
  docs/ lyrics/ config/ scripts/`), its logs and its capture scripts.
- The people kit is copied, not linked, so the sibling projects stay untouched: `blender/ep/` with the figure library
  in `assets/figures/` and `assets/mpfb/`. It comes from All Systems Operational's copy, where its author published it
  under MIT, rather than from Ever Present, which stays private and all rights reserved; the files are byte-identical
  either way (`blender/ep/README.md`).
- Same environment pins as All Systems Operational (`pyproject.toml`, `uv.lock`, `package.json`, `package-lock.json`,
  names changed).

## 2. 2026-11-20 — Licences: the series default (agent; for the human to confirm)

- MIT for code (`LICENSE`, needed anyway for the vendored kit) and CC BY-NC-SA 4.0 for the video and assets
  (`LICENSE-media.md`), as in All Systems Operational and Share the Shares. Set now so the vendored kit carries its
  licence; the human can change the media licence before anything is published.

## 3. 2026-11-20 — The reference photos are inspiration only (agent, from the human's "rough inspiration")

- The ballroom is an original set that borrows the reference's vocabulary: a bulb-lit proscenium arch, a wraparound
  mezzanine with a gilded plaster frieze, plum walls, tall windows with red drapes, a raised carpeted perimeter with
  tables, a long wooden floor, a bar, a staircase, a chandelier. Its layout and details are its own, and it shows no
  name, sign or identifier of the real venue.
- The photos are not used as image inputs to any generator (no img2img, reference or style conditioning) and never
  appear on screen: they show a real, recognisable place and are someone's photographs. They stay git-ignored and
  out of the release (the manifest lists them by hash only). If a generator needs a picture of the hall, it gets a
  render of our set.
- Neglect: the brief's 2015 hall is already past its best (faded paint, water stains, missing bulbs in the arch,
  dulled gilt, patched carpet, string lights added cheaply over the old fittings) and gets shabbier towards 2026,
  alongside the artifacts.

## 4. 2026-11-20 — Picture route: Blender guides, generated look (agent; proposed at the M0 gate, decided at M4)

- The brief's "Generated" column needs a couple dancing West Coast Swing in a slot, on the counts, and a Follow who
  stays the same person. Generators don't know the dance and won't hit the counts, so the working plan renders the
  hall and the dancers in Blender (Ever Present's people, a sugar-push and rotation rig keyed to the beat grid) and
  uses those renders as depth or pose guides for LTX-2.3 with the union-control IC-LoRA, conditioned on a reference
  image of the Follow. Ever Present tested this route at its M6 look test: the layout and camera held and the result
  looked photographic (its production log 30).
- The decline is then a dial: guide strength and conditioning ease off as the year counter climbs (2015 tight, 2026
  loose), so the drift, fused hands and cloned crowd come from the model, as the brief wants, but where the shot list
  puts them. Chaining from last frames or an older model stays the fallback the brief names.
- The M4 look test compares this with plain image-to-video from generated stills on the same shots before anything is
  committed.

## 5. 2026-11-20 — The post-filter arc on a Suno take (human interventions 7)

- The brief planned per-section strengths only for an ACE-Step take. The human asked for the arc on this Suno take
  ("see if it's audible"): music-deslop's `--strength` with `--source suno`, run by the agent on the human's mixes
  (the draft is not post-filtered; the post-filtered raw take, `audio/postfilter/sugar-push-deslopped.wav`, is not
  used in the mix). Strengths per section are the brief's table; boundaries come from the M2 timing map, with
  crossfades at phrase boundaries; every value is logged.
- Decisions 2 (licences) is confirmed by the human.

## 6. 2026-11-20 — M2: the cut list conformed to the take (agent; for the M2 gate)

- **No lead-in.** The count-in is inside the intro (bars 3–4), not over black before it, so the song starts the video.
  S1.1 is bars 1–2 (black, the opening card, the door opening, with the instructor's first "five… six…" from the dark),
  S1.2–S1.4 one bar each, and S1.4's REC dot comes on with the dancers' first count 1.
- **Cut rule.** A shot starts on its lyric line, moved onto the bar's 1 if one is within 0.45 s, else onto the nearest
  beat; a sung pickup before the bar is heard over the previous shot. The "Rotate" shots and most whisper shots cut
  on the beat before the voice, so the shot is up when it's heard. S9.9 cuts on the drop itself.
- **Inserts.** The take is 4:15 against the cut list's 3:15, mostly held notes and instrumental bars. Rather than
  stretch shots past the brief's 2–4 s, 14 inserts take the gaps: S3.2a–b and S6.2a–b (each pre-chorus's second
  line), S4.6a, S6.8a, S11.6a, S11.7a (the held "anymore"s), S4.7a–c (chorus 1's 12 s instrumental and its doubled
  whisper), S5.8a ("door" held into the rotation), S8.3a (the bars before "Never") and S12.2a (the outro's extra "The
  faces change"). Each has a picture line in the config; none adds a motif appearance, so the undercurrent's counts
  stay as the brief sets them.
- **Outro.** Suno sings both "Sugar… push"s inside bar 89, so S12.1 takes both and S12.2 starts at bar 90.
- **Counts on screen** (S4.1–S4.3 and their repeats) are marked on the sung words ("One", "two", "Sugar", "push",
  "Five"), not on the dancers' beats; the M3 overlay design decides which the viewer sees.

## 7. 2026-11-20 — No post-filter arc: full strength throughout (human interventions 8)

- Replaces decisions 5 and the brief's "Audio filter arc" table: the final master gets one music-deslop pass at full
  strength (`--source suno`, the m6f_10k checkpoint), as the raw take and the draft did. The decline is carried by the
  picture alone; the human's reason is intelligibility ("The genre makes it hard enough to understand the lyrics
  as-is").
- `scripts/postfilter_arc.py` and `config/postfilter_arc.json` stay as the record of the M2b test; the arc mix is in
  `archive/audio/m2b/`.
- Review audio from here on is the full-strength post-filtered draft (`audio/postfilter/sugar-push-draft-deslopped.wav`:
  0-sample lag to the draft, same length, so the timing map holds for it).

## 8. 2026-11-20 — M3: one shared world, three parts in parallel (agent)

- `config/world.json` fixes the hall's frame for every Blender part: a 20 × 32 m interior (ceiling 10 m), the wooden
  dance floor's top at z = 0 with a raised carpeted surround (z = 0.18), the proscenium stage at +Y, the wraparound
  mezzanine at 4.2 m on the other three walls, one door at the −Y end (entrance and exit, EXIT sign, coat rack). The
  class dances in seven parallel slots along X, lanes 2.4 m apart in Y; the Follow starts in the middle lane with
  Lead 1, and each "Rotate!" moves every follow one lane toward −Y. Sizes are a large ballroom of the reference's
  kind, not its measurements (decisions 3).
- M3 is built in three parts at once, each by a subagent working in its own files and reviewed by the lead agent
  before anything is committed: the overlay kit (Remotion), the ballroom (Blender) and the dance rig (Blender). Each
  writes its log draft in `log/drafts/`; the lead agent merges them into the logs.

## 9. 2026-11-20 — M3 overlay kit: the subagent's proposals (for the M3 gate)

Full reasoning in `log/drafts/m3_overlays.md` ("Proposed decisions"); the human's answers decide them.
- One look: Jost in ivory with a dark halo for what's said on the floor; a drawn 5×7 dot-matrix camcorder face for
  the year and REC; one mint accent (the slot line, the lower-third rule, the banner glyph, the modal's "Yes"); hard
  cuts on the beat, short fades for labels.
- The year counter is a camcorder date stamp showing the year only (a time would caption the clock motif), on every
  shot except the break's darkness and the bridge; the 2019→2025 roll lands on 2025 on the sung "name".
- Counts follow the sung words, which settles decisions 6's open point (the dancers keep the real count); the final
  chorus adds a row of eight beat pips for "counts speed up".
- The slot line and the REC dot read per-frame JSON tracks to be exported from the Blender cameras (format in the
  draft); the door sign is a Blender texture (`assets/gen/tex/door_sign.png`) and a corner-pinned overlay.
- Invented wording: the modal's "Yes"/"No"; end-card credit lines ("Numbers on screen" cites F1 and F7, and F7 is
  still unverified); placeholders: the repo link, the intervention count, the audit line, the video credit.

## 10. 2026-11-20 — M3 ballroom: the subagent's proposals (for the M3 gate)

Full reasoning in `log/drafts/m3_ballroom.md` ("Proposed decisions").
- The hall is upstairs: the street windows are on the +X wall, and the apartment window across the street sits level
  with them.
- The wall clock is on the −X upper wall, visible from both ends of the hall; the DJ booth is on the stage, house left.
- When the hall's lights cut (S9.5–S9.8), the street and the battery EXIT sign stay on; in the break's darkness (S9.9)
  only her phone, the apartment window and the camcorder's tally are lit.
- The apartment window is dark in 2015, glows faintly and empty in 2025, and is lit blue with the still silhouette in
  2026 (and stays lit).
- Dead bulbs stay dead in later years and cold LED replacements fill some gaps, which is why the light cools.
- Lead agent's fix: the door's "Cover +$3/mo" card is up from 2019 only (production log 9).

## 11. 2026-11-20 — M3 dance: the subagent's proposals (for the M3 gate)

Full reasoning in `log/drafts/m3_dance.md` ("Proposed decisions").
- Chorus 1 is danced by the Follow and Lead 2 (the cut list's S3.2; the lead agent's brief had said Lead 1).
- The dancers keep the real count: count 1 of the first sugar push is the chorus's "One"; the sung "sugar on three"
  then falls on the dancers' 5. Chorus 1 is four sugar pushes.
- The rotation: follows let go just before the release beat and walk six steps; the class starts again on bar 16.1
  with each couple on its own pattern, so the floor is never in unison (uniformity is saved for the artifacts).
- The follow at the −Y end walks round the slots' ends (18.6 m on the beat) and joins her new lead on bar 22.4.
- The floor-level side camera hides the couple between it and the main lane in the guides.
- Partners anchor about 0.8 m apart, closer than real dancers, because the library's arms are about 15% short.
- Patterns so far: sugar push, left side pass, underarm pass; no whip yet. Guides at 1280×704: depth and OpenPose
  joints with hands and feet.

## 12. 2026-11-20 — The dance, second pass: the connection drives it; the main couple recast (agent, from human interventions 9)

- **Recast:** the Follow is fig 17, Lead 1 fig 26 and Lead 2 fig 34 (26 and 34 share build, outfit and hair, for S3's
  "Lead 2 looks almost like Lead 1"). Figs 19, 14 and 46 leave the cast altogether, so the old pairing never dances
  together, even at the back of the class. The instructor (fig 13) and the rest of the class keep their lanes. The
  Follow's M4 reference image starts from the new figure.
- **The model is the instructors' physics:** the connection is a spring (damped), the lead's frame is steady, the
  follow is a point mass on a frictionless plane: she keeps travelling where she was sent until the connection
  redirects her, and settles only in her anchor. The lead's body leads a little ahead of the beat and steers her
  through the spring like a controller (the human's "PID"), so her timing comes from the connection and lands a
  little behind. Nothing runs on rails: smooth acceleration, overshoot and settle, a stretch on 1 and a compression
  on 4 that read from across the room, wider slots, and per-dancer timing and slot drift.
- **Vocabulary:** tuck turns, whips, extended patterns and combinations of all of them with the sugar push and the
  passes, and some ornamentation (styling, syncopated anchors) at this slow tempo. The chorus stays sugar-push led
  (the brief: "the sugar push is the chorus").
- Built by a subagent on the M3 rig; its proposals come back as decisions 13.

## 13. 2026-11-20 — M3 dance, second pass: the lead's corrections and the subagent's proposals (for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Proposed decisions"); production log 11.
- **Leads recast again, for height (agent).** Decisions 12's leads were wrong on two counts:
  - figs 26 and 34 stand 1.97 and 2.05 m on their rigs' head bones against the Follow's 1.62 m, so they hid her in
    the passes and the whip;
  - they don't share hair, as decisions 12 said.

  Lead 1 is now fig 18 and Lead 2 fig 44:
  - about 1.75 and 1.72 m;
  - both in the dark suit, with dark hair (`afro01` and `short02`);
  - MakeHuman weight 0.38 and 0.70, so close in height and outfit but not in build.

  Fig 08 is nearer fig 44's build, but at 1.57 m he would be shorter than the Follow. Figs 26 and 34 leave the cast.
  The leads' wardrobe on screen is set at M4.
- **The arms corrected to adult-average proportions (agent, from the review).** Drillis and Contini give upper arm
  0.186 H and forearm 0.146 H.
  - The correction applies to every dancer, on local copies only; the library file is untouched.
  - The upper arms were about 23% short: they are scaled ×1.26–1.33, and the forearms ×1.01–1.11.
  - Couples now dance in open position at about 1.0 m pelvis to pelvis instead of 0.65 m.
  - The guides show the corrected proportions.
- **The subagent's proposals:**
  - **The connection model as built.** It is not fully physical: the spring's rest length varies by phase, pulling her
    toward where the lead's frame offers her. A version with a fixed rest length, where the lead's body was the
    actuator, was tried and dropped: it flung her off course in passes.
  - **Timing:** leads land about 22 ms ahead of the grid and follows about 25 ms behind; nobody is on the grid.
  - **Stretch and compression** against a 1.0 m rest: +0.17 to +0.19 m on 1, −0.44 to −0.49 m on 4 in the sugar push.
  - **Vocabulary:** eight patterns. "Extensions" are read as the 8-count extended patterns; there is no extended whip.
  - **Sequences:** verse 1 runs UAP, SP, XLSP, WHIP, TUCK against S2.1–S2.8; chorus 1 is SP, SP, TUCK, SP.
  - **No change to `config/world.json`:** the couples use about 2.4 m of the 4.4 m slot line. The leads' home is at
    x −0.05.
  - **Ornaments** stay sparse and seeded.
  - **Closed-position contacts** in the whip are by design.
- **Open for the human:**
  - whether the springiness reads;
  - whether the timing offsets are the right size;
  - whether the whip is right as built;
  - whether a tuck turn belongs in chorus 1;
  - whether the longer travel is worth the follows' lower walk: their hips drop 10–19 cm on long strides.

## 14. 2026-11-20 — M3 dance, third round: the leads signal first (agent, from human interventions 10; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Third round"); production log 12.
- **The leads signal first, as built (subagent's proposal 12, accepted).** Every signal is scheduled earlier; no
  response was made later.
  - His prep for every pattern starts on the & before 1.
  - **Tuck turn:**
    - the tuck from about 2&, her wind-up on 3;
    - his hand up by 3&;
    - her turn from 4, spread evenly over 4 & 5;
    - the hand starting down when she is about three-quarters round.
  - The underarm pass, the free spin, the sugar push's send and the whip follow the same order.
  - Her response delay now applies to his own body moves, not only to the place his frame offers her.
  - In the rotation the hands open before she walks.
- **The signal audit is a standing check (subagent's proposal 13, accepted).** `checks.json` holds two sections:
  - `signals`: every lead-to-follow pair, per pattern, in every span;
  - `yaw`: everyone's turning rate and acceleration.

  Thresholds for any later pass:
  - no pair at or below +0.1 beats;
  - no follow over 520°/s on the solved shoulders;
  - no raised hand starting down before 70% of her turn.

  Round 3 meets all three:
  - the smallest lead is +0.21 beats;
  - the follows peak at 488°/s;
  - the earliest hand starts down at 75%.
- **Her turns peak under 500°/s at the price of a quicker start (subagent's proposal 14, open).** Planned yaw
  acceleration reaches about 6,300°/s², and the solved hips about 3,250°/s². The alternative is a softer start and
  a slightly faster peak; with ramps of 22% at each end the peak is about 510°/s.
- **The lead's own check:** an independent measurement on the solved joints agrees with the audit within about a
  tenth of a beat (production log 12, lead agent's review). It covers all 14 tuck turns and 10 underarm passes in
  the spans.
- **Open for the human:**
  - do the leads now read as leading, the tuck turns above all, or is any signal now too early? His prep shows about
    a beat before her walk-in, and his raised hand about half a beat before her turn.
  - is the quicker start to her turn smooth enough?

## 15. 2026-11-20 — M3 dance, fourth round: from the follow's side (agent, from human interventions 11; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Fourth round"), including the follow's-view table for every
pattern; production log 13.
- **The follow's-view rule is the standing test (subagent's proposal 15, accepted).**
  - **The rule:** if she executes a move herself on a cue (a turn, a spin, going under the arm, closed position,
    walking to the next lead), that cue must be readable on the solved joints by the count before she responds. If
    the connection carries her, the cue only has to come first.
  - **Readable** means big enough to see or feel, not merely begun: the magnitudes in `dance_audit.READ`, results in
    `checks.json` `signals.readable`. The onset audit (decisions 14) stays beside it.
  - **Thresholds for later passes:** no failures. On 3 the tuck's hand is at least 15 cm across and her shoulders are
    wound at least 25°.
  - **Round 3 failed the rule** 34 times across the three spans, plus 6 at the rotation; round 4 never fails it.
- **The tuck turn as built (subagent's proposal 16, accepted).**
  - **The tuck,** on 2 to 2&: his left hand draws her right hand about 22 cm across, toward her left hip, and his
    frame turns about 18°.
  - **Her wind-up** answers the tuck: on 3 she is wound about 30° at the shoulders and 20° at the hips.
  - **The raise** comes out of the tuck: at her shoulder by 2.9, over her head by 3.05.
  - **Her turn** is on 4, over 4 & 5, under 500°/s. The hand comes down at about 85% of her turn.
  - **The free spin** uses the same prep.
- **The whip's open arm and the underarm pass's earlier raise (subagent's proposal 18, accepted).**
  - The whip's open arm is readable on 1.
  - The pass's raise is readable before 2.
  - A raised hand stays at least 6 cm above her standing height while she dips under it.
- **The rotation's release stays on beat 54, before the call (subagent's proposal 17, not adopted; agent).**
  - **Her cues come first:** the instructor's raised arm (readable at beat 51.9) and "Thank your partner" (35.15 s,
    beat 52.8). On the joints, the follows have moved 25 cm only at 54.3–54.5, as "Rotate!" starts (36.32 s, beat
    54.55), so they move on the call, as a class that knows the rotation is coming would.
  - **The cost of waiting:** releasing two beats after the call would cut the 12 counts before chorus 1 to 10 and
    reshape them. It would also leave S3.1's opening second static; the cut list has the follows shifting down the
    line through that shot.
  - The switch `rotate_wait_beats` (default 0) stays in the code.
- **Open for the human:**
  - should the class wait for "Rotate!" before letting go (the agent recommends not)?
  - is the tuck the right size from the side camera, or too big for social dancing? A smaller tuck is a one-line
    change.
  - from her eyes, can she see what is coming on the count before?

## 16. 2026-11-20 — M3 dance, fifth round: unhurried hands, the hand up by 3; the underarm pass sent back (agent, from human interventions 12; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Fifth round"); production log 14.
- **Unhurried hands are a standing rule (subagent's proposal 19, accepted).**
  - No wrist moves more than 0.25 m up or down at a peak faster than 1.3 m/s (`checks.json` `vertical`).
  - Connected raises take about 1.4–1.85 beats and lowers about 1.8, keyed minimum-jerk.
  - Hands are taken and let go over about a second, and styling eases a second each way.
  - Two moves at 1.31–1.33 m/s are to be brought under the limit.
- **The tuck turn's hand is up on 3 (subagent's proposal 20, accepted).**
  - It is at least 90% of its raised height on 3.0; as built, 96–100%.
  - The tuck draws the hand across from 1, and the raise scoops up out of it.
  - The free spin's prep and send work the same way.
- **The underarm pass as built is not accepted (subagent's proposal 21; agent).** She goes under his arm, but passes
  0.28–0.30 m off his line, and in 9 of 10 passes their noses come within 3–9 cm. From the side she walks into his
  face. The sixth round must:
  - keep the pass under the arm (the `underarm` check stands);
  - keep every partner's nose at least 25 cm from the other's at all times, in every pattern;
  - keep her raised forearm and hand off his head;
  - limit her ducking to a few centimetres, with the arch high enough to pass under.
- **The underarm pass's hand on 2: the agent's rule replaces the subagent's (subagent's proposal 22, not adopted).**
  - The subagent proposed judging the hand as up and over her head by 2&.
  - At 1.44–1.60 m on 2 it is at her eyes, no higher than in round 4. The human called that same height too late for
    the tuck turn on 3.
  - The rule: on 2, the joined hand is at or above the top of her head; on 2&, it is over her head. If the arms can't
    reach that at the stretch, she is closer on 2 (her walk-in is carried by the connection) or he steps into the
    raise.
- **Also for the sixth round:**
  - **Sideways snaps:** the tuck's scoop moves the hand 11–16 cm sideways in 0.1 beat, and 4 cm in a frame at 3.0.
    Hand speed relative to the dancer's own body is to be limited in every direction, not only vertically.
  - **Single-frame wrist jumps:** 31 in chorus 1, mostly where the whip's closed position lets go.
  - **One free spin's start:** acceleration and jerk rose from 6.5 m/s² and 69 m/s³ to 7.8 and 83; bring it back.
- **Open for the human:** is the slower hand speed unhurried, or now too slow (open question 13)? Open question 12
  (the underarm closeness) is answered by the rule above, not put to the human.

## 17. 2026-11-20 — M3 dance, sixth round: room under the arm; her lunge and the joined hand's speed sent back (agent, from decisions 16; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Sixth round"); production log 15.
- **The underarm pass's geometry as rebuilt (subagent's proposal 23, accepted; its lunge and hand speed not).**
  - He steps out 0.5 W, turns his left side to her path by 3, and steps 12 cm into the raise after his rock back.
  - She passes his side 0.34–0.47 m off his line, and goes under his arm at 83–103% of the way from his shoulder to
    the hands.
  - The joined hands travel over her head at his standing height + 3 cm where both arms reach. Both look along their
    own paths.
  - **The hand on 2** is at or above her head top, except with the shortest lead (1.68 m): level in one pass and 2 cm
    under in another. That is accepted as the reach limit at 1.2 m apart, since it is 10 cm over her head by 2&.
  - **Not accepted:** her lunge on 3 and the joined hand's speed (below).
- **Room between partners is a standing rule (subagent's proposal 24, accepted).**
  - Noses are at least 25 cm apart at all times, in every pattern, closed position included (`checks.json`
    `closeness`).
  - Her forearms and hand stay at least 10 cm from his head in the underarm pass.
  - The bodies' limit is 0.58 m pelvis to pelvis, a quarter less under the arch. In the whip's closed position each
    partner looks well to their own left.
  - **Cost, for the human at the gate:** the sugar push's compression now stops at 0.55–0.56 m pelvis to pelvis (was
    0.48–0.50). Open question 1 (does the compression on 4 read) covers it.
- **Hand speed in every direction is a standing check (subagent's proposal 25, accepted with a change).**
  - Deliberate moves over 0.25 m peak at most 1.3 m/s, and frame jumps over 3 cm are counted.
  - **The change:** a lead's connected hand is also measured in the world (what the camera sees), not only against
    his own body. The chest's turning frame hid his hand sweeping at 1.34–1.73 m/s in the underarm pass while his
    chest turned.
- **No snaps from switches (subagent's proposal 26, accepted).**
  - Nothing that depends on a partner switches off with the last hand.
  - Hands go round the partner, not through her.
  - The raised point stays softly under the arms' highest meeting height.
  - Every wrist target passes a 35 ms low-pass.
- **For a seventh round:**
  - **Her lunge in the underarm pass.** Her pelvis drops a median 24 cm below standing on 3 (head 26 cm), against 7 cm
    in a sugar push and 13 in a left side pass; from the side it is a deep lunge. The subagent's open question 15 asked
    whether it reads as a duck or a stumble. The agent answers it: neither is wanted. Her pelvis should drop no more
    than in a left side pass (about 13 cm), and ideally about a sugar push's. The likely fix is a shorter step to 3 or
    the trailing heel lifting, even though that touches the feet in every pattern. It must also not deepen any other
    pattern.
  - **The joined hand's speed in the underarm pass:** at most 1.3 m/s in the world and against his unturned pelvis.
    This answers the subagent's open question 16 (leading her through, or pulled along?) the same way: his hand should
    lead her through the pass, not chase her.
  - **Frame jumps:** 148 are left over 3 cm, most in the whip's closed-position turn (3–5.5 cm) and 21 at the
    underarm pass's end. Take them toward zero.
  - **Fingers on her head:** his fingers touch her head mesh in the equal-height couple's two passes (3–4 frames, up
    to 4 cm). Make it none.
- **Open for the human:** open question 14, whether S2.5's whip needs a true cheek-by-cheek hold ("his lips near her
  ear"), which would put her to his right and change the whip's path.

## 18. 2026-11-20 — M3 dance, seventh round: no lunge, his held hand at walking speed (agent, from decisions 17; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Seventh round"); production log 16.
- **Toe-off, and where a travelling step lands, in every pattern (subagent's proposal 27, accepted).**
  - A standing foot lifts its heel about the ball as the body passes it, up to 55°.
  - A travelling step lands 0.4–0.6 of the way to the next one, whichever keeps the longer reach shortest.
  - A swinging foot holds the hips down only as it leaves and as it lands.
  - **As built:**
    - the underarm pass's pelvis drop is 8.4 cm median (round 6: 24 cm);
    - the left side pass's is 5.9 cm (13);
    - no other pattern's drop is more than 0.5 cm deeper than in round 6.
- **The pelvis drop is a standing check (subagent's proposal 28, accepted).**
  - Recorded per pattern, for follows and leads, in `checks.json` `pelvis_drop`.
  - The underarm pass stays at or under 13 cm.
  - No pattern gets more than a centimetre deeper than in round 7.
- **His held hand in the world (subagent's proposal 29, accepted).**
  - A lead's hand holding hers is measured at the faster of its world speed and its speed against his unturned pelvis.
  - The world speed is now 1.17–1.29 m/s in every pass.
  - Against his pelvis it is 1.26–1.43 m/s, over 1.3 in six passes. That is accepted for now: the camera sees the
    world speed, and slowing it further would move the passing distance. The target stays at 1.3.
  - This answers the subagent's open question 17; it is not put to the human.
- **His fingers clear of her head (subagent's proposal 30, accepted):** no contact in any span.
- **Held for the human's notes, then the next round:**
  - 157 frame jumps over 3 cm, most in the whip's closed-position turn;
  - her own raised forearm into her own head mesh, up to 9 cm, worst in follow6's underarm pass and tuck turn. This
    was there in rounds 5 and 6, but in more frames now.

## 19. 2026-11-20 — M3 dance, eighth round: the underarm pass is a right side pass under the arm (agent, from human interventions 13; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Eighth round"); production log 17.
- **The underarm pass as a right side pass under the arm (subagent's proposal 31, accepted).**
  - He keeps facing her and turns to his right after her: 32–50° when she is level, 180° by 4.9.
  - She passes his right side. His raised left arm crosses his midline above his head to her, and she turns to her
    left under the hands on 3&4.
  - As built, 10/10 passes are under the arm, with noses at least 36 cm apart and her pelvis drop 3–6 cm.
  - **Open for the human:** the direction of her turn (open question 18). Rounds 4–7 had her turn to her right. The
    agent's brief described a turn to her left, and turning to her right as she passes his right shoulder brought her
    forearm within 2 cm of his face.
- **The underarm check is judged in his body frame (subagent's proposal 32, accepted).**
  - It is a standing rule in `checks.json` `underarm` `under_ok`: when she is level with him, she is on his right, his
    left wrist has crossed his midline, and it is at least 10 cm over her head top.
  - His turn against her angle round him is reported.
  - The old test, her head crossing the plane from his shoulder to the hand, is reported only. It passed a wrong move
    for four rounds (human interventions 13).
- **The onset audit drops "his turn → her turn" from the underarm pass (subagent's proposal 33, accepted).** He turns
  after her by design. His raise and his step out still lead her.
- **Her arms in the pass (subagent's proposal 34, accepted as a goal; not yet met).**
  - Her raised elbow points ahead and up under the arch, and her free arm stays in.
  - **Not met:** her left upper arm still goes 9–10 cm into his torso at about 4.1–4.2, as she finishes her turn by
    his right side (7–10 frames per span). It is to be fixed with the next round.
- **Held for the human's notes, then the next round:**
  - her turn's direction (open question 18);
  - her free arm in his body;
  - 124 frame jumps over 3 cm, mostly in the whip;
  - his held hand against his unturned pelvis, 1.30–1.42 m/s in five passes (world speed under 1.31);
  - her own forearm into her own head mesh (decisions 18).

## 20. 2026-11-20 — M3 dance, ninth round: nothing through the bodies; the whip's closed position to be offset (agent, from human interventions 14; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Ninth round"); production log 18.
- **The subagent's proposals 35–40 are accepted.**
  - **35, the mesh contact test:** "inside" is confirmed by rays. Round 8's "9 cm into her own head" was the old
    test's error; her forearm lay on her hair.
  - **36, `contact_audit` as a standing check:** a hand resting on a partner sits within about 1 cm of the surface by
    the median, and nothing else goes into a body.
  - **37, her free arm tucked in** through the underarm pass and her turn by his side. No limb is in his body outside
    the closed hold, against 9–10 cm before.
  - **38, a raised forearm clears its own head.** At most 2 cm remains, in two underarm passes.
  - **39, landings without a snap:** frame jumps 124 → 64.
  - **40, the closed hold rests on her:** his hand on her back's surface, her palm on his upper arm.
- **The agent's answers to the subagent's open questions 19–22.** None is put to the human; these are how the moves
  are danced or how the figures are built.
  - **19, the whip's closed position is offset now.** She stands to his right, right hip to right hip, his right leg
    between her feet, as the whip is danced. The legs no longer pass through each other: the thighs overlap 13–14 cm
    now, square to each other. The whip's paths and footwork change to suit.
    - The heads stay turned aside, with noses at least 25 cm apart.
    - The cut list's S2.5 ("his lips near her ear", open question 14) is for the human to judge on the offset hold
      once it is built.
  - **20, his right hand goes further round her back,** toward her spine, in the offset hold, so his forearm clears
    her side.
  - **21, his free right hand stays clear of her** as she passes his right side in the underarm pass.
  - **22, the shirt tear and neck patch at a shoulder raised past about 150°:** a fix in the figure (weights or a
    corrective shape) before M5. Recorded for M5, not in the dance rounds.
- **Also for the tenth round:**
  - the 64 frame jumps left (most as the whip's hold forms and lets go, which the offset hold rework touches);
  - his right hand letting go of her back at 1.47–1.67 m/s.

## 21. 2026-11-20 — M3 dance, tenth round: the whip's offset hold, no leg through a leg; the closed turn's footwork to be rebuilt (agent, from decisions 20; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Tenth round"); production log 19.
- **The subagent's proposals 41–45 are accepted.**
  - **41, the whip's offset closed position.** They hold 0.34 m apart, each facing 35° left of the line to the
    other, and turn round a point between them, 0.12 m from him. She trails the turn, so the offset is a median 23°.
    He turns to his right from 2, and she turns into the hold from 2.2.
  - **42, no leg through a leg, as a standing rule.** The partners' thighs and shins stay 4 mm apart: the knees turn
    away. Their feet stay 9.5 cm apart on the floor in the plan. Thigh, shin and foot overlaps went from up to 13.8 cm
    to none, except 9 frames of feet in the Follow's whip at 5.5.
  - **43, his right hand on her left shoulder blade,** 12 cm to her left of her spine. This departs from decisions
    20, which asked for her spine: there his forearm crossed her back 3.9–5.7 cm in. The shoulder blade is the usual
    closed hold.
  - **44, the whip lets go over 5 to 6.4.** His hand comes off her back at no more than 1.01 m/s (was 1.47–1.67).
  - **45, a lead's free hand keeps 8 cm further from her** than her free hand keeps from him. His fingers are off her
    hip in the underarm pass.
- **The agent's answers to the subagent's open questions 23–25.** None is put to the human; these are how the whip
  is danced.
  - **23, each right foot between the other's feet:** rebuild the closed turn's footwork in the couple's turning
    frame, with the 3&4 triple stepped round the turn's centre. As built, his right foot is between hers 24% of the
    closed turn and hers between his 1%. The legs must stay clear.
  - **24, his forearm resting about 2.5 cm into her back:** accepted as the hold's pressure, and it must not get
    worse. Clearing it would need her closer or his elbow higher: a ballroom frame, or no offset.
  - **25, his left arm in the closed turn:** lowered and bent. The joined hands sit at about her waist to chest
    height, closer in, as a social whip holds them, not straight out at her shoulder height.
- **Also for the eleventh round:**
  - his palm going 5.7–6.2 cm into her back as the hold forms on 2.5;
  - her fingers up to 3.8 cm into his torso as she lets go;
  - her left hand dropping off his arm at 1.16 m/s at the end of a whip, to be under about 1 m/s;
  - the 58 frame jumps (36 in the whip, 21 in the underarm pass).
- **Still open at the M3 gate:** S2.5's "his lips near her ear" on the offset hold (open question 14), for the human.

## 22. 2026-11-20 — M3 dance, eleventh round: the whip's triple stepped round the couple, his left arm down; frame jumps and one anchor sent back (agent, from decisions 21; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Eleventh round"); production log 20.
- **The subagent's proposals 46–50 are accepted.**
  - **46, the whip's triple stepped round the couple.** Each step of 3&4 lands in the dancer's own frame at the
    middle of its stand: right feet 19 cm to their own right, between the partner's, and left feet under the hip.
    Most of the turn is on the triple. Each right foot is between the other's feet 60% and 67% of 3 to 5 (was 24% and
    1%).
  - **47, a wider feet pass:** swings curve up to 24 cm, the feet are kept 11 cm apart in the plan, and the knees'
    pass runs up to eight times.
  - **48, his left arm lowered and bent in the closed turn.** The joined hands sit between her waist and chest, and
    may rise to about 0.45 of the way from her pelvis to her shoulders. His elbow is bent at about 100° and down.
  - **49, his hand goes round her to form the hold,** not through her. It now goes at most 3.7 cm in, against 6.2.
  - **50, her hand lets go of his arm over a beat,** at no more than 0.99 m/s.
- **Sent back for the twelfth round:**
  - frame jumps up from 58 to 85: 17 new ones in the joined hand on 3–4.5, cause not found;
  - rotation 1's whip anchor 2.1 cm deeper (8.1 cm at 7.16);
  - one held hand at 1.32 m/s;
  - new small contacts outside the holds (fingers on a thigh, a forearm on his lower torso), at most 2.2 cm.
- **Not met yet:**
  - his palm forming the hold, 3–4 cm in against about 1;
  - one frame of thigh in thigh, 10.5 cm.
- **The agent's answers to the subagent's open questions 26–28.** None is put to the human.
  - **26:** find the cause of the new jumps. Raising the joined hands may help, but doesn't stand in for the cause.
  - **27, the three whips with the right feet between only about 30% of the time** (the Follow's among them): shorter
    steps nearer the centre. Feet that touch by a few millimetres are acceptable where that can't be done. Feet that
    pass through each other are not.
  - **28, rotation 1's anchor:** not accepted. It is at the anchor after the walk out, not in the triple.
- **Also for the twelfth round:** his wide, bent-kneed stance on 4& narrowed to a social whip's, and his knees not
  coming in on 5e–5&.

## 23. 2026-11-21 — M3 dance, twelfth round: hand jumps halved; her raised elbow's snap and the bowed knees sent back (agent, from decisions 22; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Twelfth round"); production log 21.
- **The subagent's proposals 51–56 are accepted.**
  - **51, the arms' frame-to-frame causes fixed at the source:** damped palm passes, a limit on the forearm's twist per
    frame, her whip elbow's pole, and his palm's direction. Hand jumps went from 85 to 40.
  - **52, corrections onto her back low-passed in her chest's frame.** His palm goes at most 0.7–1.4 cm in.
  - **53, the knees' turns planned over the whole span.** Knee jumps over 6 cm, every dancer: 989 → 213.
  - **54, the whip's footwork searched per whip.** No foot passes through a foot, and each right foot is between the
    other's 70% and 84% of 3 to 5.
  - **55, the joined hands in the whip at 0.46** of the way from her pelvis to her shoulders, at most 1.24 m/s in the
    world.
  - **56, the underarm pass's arch height low-passed.**
- **Sent back for the thirteenth round:**
  - **Her raised elbow snaps across her head in one frame.** There are 23 jumps over 10 cm, up to 36.5 cm, in the tuck
    turns and underarm passes. This was found in the agent's review; the standing jump check watched only the wrists.
  - **The bowed knees** on 3& (hers), 5–5e (hers) and 5& (his), to be fixed by where the feet land.
- **The agent's answers to the subagent's open questions 29–33.** None is put to the human.
  - **29, the bowed knees:** not accepted (above).
  - **30, rotation 1's anchor at 3.4 cm:** accepted.
  - **31, the held hand at 1.55 m/s against his pelvis, 1.22 in the world:** accepted for now.
  - **32, limb jumps as a standing check:** yes, for elbows, knees and ankles, with ankle landings counted apart.
  - **33:** solve a few frames ahead of each span.
- **Standing rule added:** frame-to-frame continuity is checked on every limb joint, not only the hands.

## 24. 2026-11-21 — M3 dance, thirteenth round: her elbow continuous, limb continuity standing; a dancer's own legs through each other sent back (agent, from decisions 23; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Thirteenth round"); production log 22.
- **The subagent's proposals 57–63 are accepted.**
  - **57, her raised elbow planned over the span,** one continuous way round her head. Elbow jumps over 10 cm 23 → 0,
    over 6 cm 86 → 0.
  - **58, the whip's closed-turn steps relaxed** so the knees stay nearer over the feet. Median knee offset 8.7 → 3.1 cm
    (his), 6.3 → 2.8 (hers).
  - **59, chorus 1 beat 72 keeps round 12's steps** for now (see 34 below).
  - **60, the hips' height planned over the span.** Hip jumps over 3 cm 24 → 0.
  - **61, a standing limb-continuity check** in `checks.json`.
  - **62, a step of 30 cm or more takes at least 0.2 s.**
  - **63, each span solved 12 frames ahead,** and her upper arm kept off his by a small push that rises slowly.
- **Sent back for the fourteenth round:**
  - **A dancer's own legs pass through each other.** Own shin lines are under 6 cm apart on 854 of 23,910 dancer-frames,
    in 160 moments, including the Follow's whip on 3. This was found in the agent's review; every leg check compared
    partners only.
  - **The knees at 5.25 to 5.75 of the whip,** where most of the remaining bow is.
  - **Her held hand in the world,** 1.31–1.36 m/s in three passes, which the standing check doesn't measure.
  - **Her forearm near his nose,** at least 21.8 cm in one pass (round 12: 27.2). To go back to at least 25 cm.
- **The agent's answers to the subagent's open questions 34–38.** None is put to the human.
  - **34, chorus 1 beat 72's bowed knees:** not accepted. Rethink that couple's way out.
  - **35, one frame of upper arms at 8.0 cm:** accepted.
  - **36, rotation 1's anchor at 5.9 cm:** accepted, inside the other whips' range and round 10's 6.0.
  - **37, the long step on 4 at up to 5.7 m/s:** not accepted. Spread the travel over the triple, keeping the pass's
    timing.
  - **38, his stance at 30 cm:** accepted for now.
- **Standing rule added:** no dancer's leg passes through their own other leg. A crossing step goes in front of or
  behind the other leg.

## 25. 2026-11-23 — M3 dance, fourteenth round: a dancer's legs through each other 1,304 → 152 frames, the whip's knees over the feet; what remains sent back (agent, from decisions 24; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Fourteenth round"); production log 23.
- **The subagent's proposals 64–71 are accepted.**
  - **64, a standing own-leg check** in `checks.json`, by joint lines and the skin mesh.
  - **65, a swing during a turn rides round with the body,** and closing steps stop beside each other.
  - **66, the plan's leg model pitches a foot in the air** as the pose does.
  - **67, the whip's way out** rebuilt. Knee offsets over 10 cm 213 → 2 (his), 164 → 28 (hers).
  - **68, a long step lifts early.** Fastest foot swing 5.7 → 4.27 m/s.
  - **69, her held hand in the standing check** and limited in the world, 1.36 → 1.28 m/s.
  - **70, the elbow plan keeps her forearm off his nose.** Closest pass 21.8 → 24.8 cm.
  - **71, a last feet pass that only curves swings.**
- **Sent back for the next round:**
  - **Her legs crossing** at count 5 of the tuck turn (63 of 70 frames) and at 3 to 3.25 of the whip (36 of 39).
  - **The regressions:** three elbow frames over 6 cm, knee jumps 152 against 147, hand moves over 1.3 m/s 9 against 6
    (one at 1.86), four frames of partners' feet, the hold slightly deeper in chorus 1.
  - **Her right foot between his** in the whips at 65–72%.
  - **Lead 1's held hand at 1.49 m/s** in rotation 1.
- **The agent's answers to the subagent's open questions 39–42.** None is put to the human.
  - **39, her legs crossing at 5 of the tuck turn:** not accepted. Change the turn itself.
  - **40, her legs crossing at 3 to 3.25 of the whip:** not accepted.
  - **41, the regressions:** all go back, her hand at 1.86 m/s first.
  - **42, her right foot between his:** 78% overall accepted, the whips at 65–72% not.
- **The next round waits** for the human's evaluation of the video and for a faster pipeline (human interventions 15).

## 26. 2026-11-24 — M3 dance, fifteenth round: her legs apart in the tuck turn, the hips' sway capped; the tuck turn put back on 4 and the whip's entry sent back (agent, from decisions 25; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Fifteenth round"); production log 25.
- **The subagent's proposals 73–79 are accepted.**
  - **73, the tuck's hand starts down at about three-quarters round,** sooner before a rotation or an underarm pass.
  - **74, the hips' sway no faster than 0.45 m/s.** Hand moves over 1.3 m/s 9 → 1, Lead 1's held hand 1.49 → 1.30.
  - **75, a pivot foot lifts from where its turn took it,** outside the whip. Knee jumps over 6 cm 152 → 88, partners'
    feet 4 → 0 frames.
  - **76, more room between a dancer's own legs,** in the plan and the pose. Her legs through in the whips 39 → 13 frames.
  - **77, her first step out of a rotation's walk turns all the way over the standing foot,** and no kick-ball-change in a
    tuck turn or a spin.
  - **78, her forearm kept off his nose within 28 cm.** Closest pass 24.8 → 25.8 cm.
  - **79, `own_legs` lists every frame through.**
- **72, the tuck turn, is accepted for its legs and not for its timing.** Its steps of 4, 5 and &5 in her own frame and the
  carried foot's take-up stay; her legs through in tuck turns went 70 → 0 frames. Spread over 3.91 to 5.85, her hips turn
  about 0.4 beat later than round 14 (half round at 5.12 against 4.77, done at 5.82 against 5.38), so she turns through her
  anchor. The turn goes back on 4, within 0.1 beat of round 14, with the legs kept apart. If that can't be done, both
  versions go to the human.
- **Sent back for the next round:**
  - **The whip's entry,** where her legs still read as crossed from 3.0 to about 3.3 (13 frames through, none in the
    Follow's): a shorter walk-in step on 2 and his left foot of 3 further back first, her turn into the hold later by at
    most 0.2 beat. With it, a pivot foot's lift in the whip (open questions 43 and 44).
  - **Found in review:** follow1's left elbow stepping 10.6 cm in one frame as the hold forms (verse 1 beat 32), and her
    hand on his upper arm 2.5 cm in there and 2.0 cm in rotation 1.
  - **The regressions,** in order: the leads' side pass 2 → 12 frames and her underarm pass 0 → 3 (own legs), chorus 1's
    whip at beat 85 (right feet between 65/65), hand jumps 23 → 30, her own head, the hold's single frames, the leads'
    vertical move at 1.23 m/s, his whip knees 3.
- **The agent's answers to the subagent's open questions 43–46** are in production log 25. None is put to the human; the
  human sees the round 15 video and can overrule the tuck turn's timing (45).

## 27. 2026-11-24 — M3 dance, sixteenth round: the tuck turn back on 4 (her legs cross again) put to the human; her feet uncrossed into the whip; the whip's dip at 2 sent back (agent, from decisions 26; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Sixteenth round"); production log 26.
- **The subagent's proposals 81 and 82 are accepted.**
  - **81, her feet uncrossed into the whip:** whips crossed 11 → 6 (87 → 15 frames), her legs through in whips 13 → 8.
  - **82, more room between the thighs in the pose:** the leads' side pass 12 → 7 frames, her underarm pass 3 → 0.
- **80, the tuck turn back on 4, is kept for now and put to the human.** Her hips are half round at 4.73 and done by 5.40
  (round 14: 4.77 and 5.38), but her legs go through each other again, 0 → 45 frames, 1 to 5 per tuck at 4.8 to 5.1, up to
  5.2 cm. Round 15's turn is 0.4 beat late with none through. None of eight other ways of placing and travelling the
  turn's steps got both. The human chooses between the two (open question 47), with the round 15 and round 16 videos.
- **Sent back for the next round:**
  - **The whip's dip at 2, first.** Her pelvis is down 4.9 to 8.7 cm at count 2 in 10 of 11 whips (round 15: 1.2 to 3.4),
    her head up to 13.8 cm. Back to round 15's in each whip, keeping the entry's uncrossed feet.
  - **Then, in order:** his forearm deeper on her back in verse 1's whips (median 0.8 → 1.5 cm); her hand on his arm in
    rotation 1 (2.0 cm); feet between (his 81% back to 84); the leads' side pass (7 frames); hand jumps (28); her own head;
    the hold in chorus 1; the leads' vertical moves (1.24 m/s).
- **The agent's answers to the subagent's open questions 47–51** are in production log 26.

## 28. 2026-11-24 — M3 dance, seventeenth round: the whip's closed position opened, pulling away; the shoulders inside their range; his forearm in her back and her arm in the tuck turn sent back (agent, from decisions 27 and human interventions 18; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Seventeenth round"); production log 27.
- **The subagent's proposals 83–87 are accepted.**
  - **83, the closed position opened** (human interventions 18): pelvis to pelvis 0.32 → 0.40 m, the chests 0.0 → 10.7 cm
    apart at the median, each leaning back from the other (+6.3° hers, +5.6° his), the joined hands between them. Whether
    it reads open enough is the human's to judge on the video.
  - **84, `shoulder_rom`, a standing check of every arm,** and the arms kept inside it: 1,234 → 176 arm-frames over. Her
    held arm in the whip 535 → 6.
  - **85, her hips go with her moved walk-in step:** the whip's dip at 2 back within round 15's + 1 cm in 8 of 11 whips,
    the rest within 0.7 cm (accepted: leaning back lowers her head about 1 cm).
  - **86, `whip_hold`, a standing check of the closed hold.**
  - **87, her hand on his arm** kept out of it: rotation 1's 2.0 → −0.1 cm.
- **Sent back for the next round:**
  - **His forearm in her back:** up to 8.4 cm in (10.7 by the capsules), median 2.7 cm in verse 1. His hand comes less far
    round her and his elbow out and up, so the forearm rests within about 1 cm.
  - **Her held arm in the tuck turn:** 117 arm-frames over, up to 71° behind her side line at 4.5 to 5. Out whatever the
    turn's timing; his hand over her head first (his reach, or a short step in on 4).
  - **The wider hold's regressions,** in order: legs through in the whips 8 → 17, elbow jumps 0 → 4, partners' feet 0 → 2,
    hand jumps 28 → 36, knee jumps 74 → 89.
- **The agent's answers to the subagent's open questions 52–56** are in production log 27. Open question 47 (the tuck
  turn on time or late) is still the human's.

## 29. 2026-11-25 — M3 dance, eighteenth round: his forearm out of her back, her way out of the whip clear; his hand back onto her shoulder blade and the tuck turn's arm sent back (agent, from decisions 28; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Eighteenth round"); production log 29.
- **The subagent's proposals 89 and 90 are accepted.**
  - **89, her pivot of 5 and her way out of the whip through the own-legs pass:** legs through in the whips 17 → 4.
  - **90, `shoulder_rom`'s twist overhead from straight up**, as a diagnostic. The gate stays round 17's measure below
    140° of elevation and the angle behind the side line above it (open question 58).
- **88, his arm as a frame, is accepted for his shoulder blade, his elbow's pole and her hand on his arm, not for his
  hand's place.** His forearm went out of her back (deepest 8.4 → 2.8 cm, the capsules 10.7 → 2.9), but his hand now sits
  at her side, fingers past her outline. The human named the connection as hand-to-back (human interventions 18), so it
  goes back onto her left shoulder blade, with some of the hold's distance given back and both leans kept.
- **Sent back for the next round:**
  - **His hand on her shoulder blade,** forearm resting within about 1.5 cm, chest gap at least about 8 cm, leans kept.
  - **Her held arm in the tuck turn:** from trial B11 (117 → 72 arm-frames, furthest behind 71 → 51°), on to none over.
    The human's note outranks the held hand's 1.30 m/s limit by 0.05 and three side-pass frames meanwhile; those are won
    back after.
  - **Partners' feet at verse 1's whip at 32** (2 frames, 1.9 cm), if cheap.
- **Accepted:** knee jumps 88 against 74, the cost of the open hold's longer swings (open question 59).

## 30. 2026-11-25 — M3 dance, nineteenth round: his hand on the edge of her shoulder blade, her arm in the tuck turn halved; paused before round 20 (agent, from decisions 29 and human interventions 19; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Nineteenth round"); production log 30.
- **The subagent's proposals 91–95 are accepted.**
  - **91, his hand on the edge of her left shoulder blade, the wrist bent round it,** the hold kept at 0.42 m: his forearm a
    median 0.0 to 0.9 cm in. Accepted for now; the hold's distance is revisited with round 20's entry.
  - **92, the whip's joined hands higher and nearer the line between them:** her held arm in the whip 6 → 0 over.
  - **93, the tuck turn** (his step in, B11; her raised shoulder blade; her way back for partners of near-equal height; his
    raised arm kept off hers): her arm 117 → 59 arm-frames over, furthest behind 71 → 54°, her legs through 45 → 29.
  - **94, two anchor steps passing each other moved apart.**
  - **95, `shoulder_rom`'s gate back to round 17's measure,** the twist from straight up kept as a diagnostic.
- **Accepted for now and sent back for round 20:** the tuck turn's new costs (his arm into hers up to 4.8 cm, her arm on his
  chest 2.8 cm, her palm on his hips 1.9 cm, his held hand at 1.34 m/s, the leads' vertical move at 1.26 m/s, the side pass's
  leg frames 7 → 10), and the last 59 arm-frames, in follow6's tuck turns.
- **Paused** at the human's request (human interventions 19). Round 20, when the human says to go on: the whip's entry
  rebuilt as a "J" led through the connection, then the items above. Open question 47 (the tuck turn on time or late) is
  still the human's.

## 31. 2026-11-26 — M3 dance, twentieth round: the whip entered as a "J", led through the connection; the hold's hitch and the legs on his step out sent back (agent, from decisions 30 and human interventions 19; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Twentieth round"); production log 31.
- **The subagent's proposals 96–98 and 100–102 are accepted.**
  - **96, the J:** his path straight back on 1 and out of the slot to his left on 2 (0.38 m across by 3); her walk straight
    and then curving into the turn. Her feet between his 73 → 90%; her feet crossed into the hold 4 → 1 whips.
  - **97, the draw:** his left hand draws the joined hands 0.33 m to his left over 1.57 to 2.42, the joined hands at most
    1.05 m/s in the world. It reads at a median 2.08 and leads her curve by a median 0.3 beat.
  - **98, `whip_entry`, a standing check,** and from now on the whip's gate for her turn's signal (open question 69).
  - **100, his steps of the J through the own-legs pass, and a whip's long steps lifted again after every pass.**
  - **101, her free hand off his hips in the tuck turn; 102, her way back held further for partners of near-equal height**
    (her arm 59 → 43 arm-frames over the gate).
- **99, her body into the hold by 3.3 and the hold taken 2.15 to 2.75, is kept for now** with its costs sent back.
- **Sent back for the next round:**
  - **the hold's hitch at 3:** hand jumps 14 → 53, wrist jumps over 6 cm 0 → 6, elbow jumps 0 → 5, his hand 2.0 cm into her
    back, his upper arm into her torso (new, 5.0 cm), her fingers on his chest. A smooth push instead of per-frame forearm
    passes, and the hold over 2.2 to 2.8;
  - **his own legs on the step out** (20 frames through, up to 4.5 cm) and hers (4 → 17): a clean cross in front or the
    other footwork; his pelvis at 2 within round 19's + 1 cm; his step back on 1 reading as a step;
  - **chorus 1's whip at 79,** where her curve starts 0.15 beat before the draw;
  - then the tuck turn's leftovers (open question 71).

## 32. 2026-11-27 — M3 dance, twenty-first round: the J's hold smooth at 3 and his step back on 1 visible; the legs in two whips and small regressions sent back (agent, from decisions 31; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Twenty-first round"); production log 32.
- **The subagent's proposals 103–110 are accepted.**
  - **103, the wrist carried from frame to frame** (at most 15° a frame, the nearer way round): the hold's hitch at 3 was
    his wrist flipping from full extension to full flexion. Hand jumps 53 → 0, wrist and elbow jumps over 6 cm 6 and 5 → 0.
  - **104, his forearm off her back as one smooth push; 105, his hand further round her side, his fingers checked after the
    push:** his forearm in her torso's capsule 5.4 → 3.0 cm at most, his upper arm out of her torso.
  - **106, the whip's joined hands cleared of both bodies after their speed limit, held 0.24 m ahead:** her fingers on his
    chest 4.5 → 2.4 cm.
  - **107, the draw sooner for a follow whose path curves sooner:** chorus 1's whip at 79 from −0.15 to 0.25 beat ahead.
  - **108, "closed entry → her turn with him" reported, not gated,** as decisions 31 asked (open question 69).
  - **109, his left foot of 1 back, his step back on 1 at least 10 cm:** his step back 5.7 to 10.0 cm, straight; his legs
    in the whips 20 → 8 frames.
  - **110, the tall leads' shorter step into the tuck turn:** her legs in the tuck turns 28 → 24 frames.
- **111, the pieces tried and switched off, is recorded** as a starting point.
- **Open questions 72–75, answered by the agent:**
  - **72:** the legs are partly fixed; the next round takes verse 1's whip at 26 and chorus 1's whip at 72 one at a time.
  - **73:** of his hand on her back and his forearm in her torso, the forearm wins. His hand stays 1.5/0.7/1.8 cm in.
  - **74:** the draw is still read against his centre of mass, and `whip_entry` is re-run after every footwork change.
  - **75:** the tuck turn's arms wait for the human's answer to open question 47.
- **Sent back for the next round:**
  - her way out of verse 1's whip at 26 (11 of her 14 leg-through frames);
  - chorus 1's whip at 72: his legs through (8 frames), his pelvis at 2 (5.5 cm), the draw 0.6 beat ahead;
  - round 21's regressions: partners' feet 0 → 5 frames, chorus 1's whip at 79 (her knee bowed and feet crossed into the
    hold, 5 frames each), two hand moves at 1.31 and 1.32 m/s, knee jumps 75 → 79;
  - his forearm against her upper arm in the hold, measured on the mesh (the capsules have been at 8.0 cm since at least
    round 19).

## 33. 2026-11-27 — M3 dance, twenty-second round: the two whips' legs fixed one couple at a time; the whip's anchor and his forearm in her armpit sent back (agent, from decisions 32; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Twenty-second round"); production log 33.
- **The subagent's proposals 112, 114, 115, 116 and 117 are accepted.**
  - **112, his steps of the J per couple:** his legs in chorus 1's whip at 72 8 → 0 frames, his pelvis at 2 there
    5.5 → 1.2 cm; her knee bow and crossed feet at 79 gone.
  - **114, a tall lead's left foot of 4 back 9 cm in the tuck turn:** partners' feet 5 → 0 frames.
  - **115, the draw per couple:** chorus 1's whip at 72 0.6 → 0.15 beat ahead of her curve; every whip within 0.1 to 0.4.
  - **116, the joined hands' push after their speed limit eased in with the hold and capped at 1.27 m/s:** hand moves over
    1.3 m/s 1/2/1 → 0/1/1.
  - **117, a mesh check of his forearm against her left upper arm** (`contact_audit`, by thirds of her arm). The capsules'
    8.0 cm was their two radii; on the mesh it's a median 2.3 to 2.4 cm, deepest 5.4, mostly at her armpit.
- **113, her step of 6 placed per couple, is kept for now:** her legs at verse 1's whip at 26 11 → 0 frames, but the anchor
  dips 2 to 3 cm deeper at 26, 32 and 72 (to 7.5, 9.5 and 10.9 cm).
- **118, the pieces tried and switched off, is recorded.**
- **Open questions 76–81, answered by the agent:**
  - **76:** neither the anchor's dip nor her leg frames are traded; the next round does both.
  - **77, 78:** his pelvis at 2 in two whips (0.9 and 0.3 cm over) and the feet between at 84/91 are accepted.
  - **79:** the knee-jump target becomes none over 10.6 cm and at most 85 over 6 cm.
  - **80:** his forearm comes out of her armpit next round.
  - **81:** pattern changes for everyone are preferred over per-couple pieces.
- **Found in review:** the whip's anchor sinks a median 5.6 cm, against at most 1.2 cm for every other pattern's anchor
  (`scratch/m3_dance/r22rev/anchor.py`), since before this round.
- **Sent back for the next round:**
  - her way out of the whip as a pattern change: her legs through at most 4 frames, no whip's anchor deeper than round 21's
    + 1 cm, and the reason the whip's anchor sinks;
  - his forearm out of her armpit (median 1.5 cm or less, deepest 3 cm or less) without elbow jumps;
  - where her left hand lands on his arm in the hold.

## 34. 2026-11-27 — M3 dance, twenty-third round: her way out of the whip clean for every whip and the anchor shallower; the rounds now wait on the human (agent, from decisions 33; for the M3 gate)

Full reasoning in `log/drafts/m3_dance_v2.md` ("Twenty-third round"); production log 34.
- **The subagent's proposals 119–124 are accepted.**
  - **119, her way out of the whip along the slot sooner and over 2.9 counts, for every whip:** her legs through each
    other in the whips 6 → 0 frames; the whip's anchor 5.6 → 4.3 cm at the median and 10.9 → 7.5 at the deepest, every
    whip within round 21's + 1 cm.
  - **120, one couple's way out over 3.0 counts** (chorus 1's whip at 85); **121, proposal 113 (her step of 6 per
    couple) withdrawn.**
  - **122, her elbow turned off his forearm in the hold, smoothed:** his forearm in her upper arm 2.4 → 2.1 cm at the
    median, deepest 5.4 → 4.1.
  - **123, the draw per whip where the new footwork moved it:** every draw 0.1 to 0.35 beat ahead of her curve.
  - **124, her left hand on his upper arm checked by thirds of his arm:** it rests on the middle third, 0.2 cm off his
    sleeve.
- **125, the pieces tried and switched off, is recorded.**
- **Open questions 82–84, answered by the agent:**
  - **82:** his forearm against her armpit, 2 cm into the mesh as the hold forms, is left. It doesn't read at the cameras'
    distance, and at M4 the video model draws the people anew from the depth guide.
  - **83:** the whip's anchor at 4.3 cm is accepted as the landing of a 1.1 m walk back in three steps.
  - **84:** the small misses from the new way out are accepted: 0.1 to 0.2 cm over a line, or a frame or three.
- **No further round is briefed for now.** What's left is below what the cameras show. The next changes wait on the
  human's notes on the J, the tuck turn's timing (open question 47) and the hold's openness.

## 35. 2026-11-27 — M4 look test: three shots, three routes, route (b) recommended; the dial widened (agent, from decisions 4 and human interventions 21; for the M4 gate)

Full reasoning in `log/drafts/m4_look.md`; production log 35–37.
- **The subagent's proposals 1–9 are accepted:**
  - **the shots:** S2.2 (2015) from the rig as designed; S6.3 (2025) and S8.4 (2026) with chorus 1's sugar push and tuck
    turn standing in, and captioned as stand-ins. The rig is extended over chorus 2 and verse 4 at M5;
  - **one camera per shot,** computed from the accepted joints, shared by the depth guide, the mask and the final look;
  - **route (b):** a depth guide with the hall in it; the Follow's reference enters through FLUX.2 keyframes restyled
    from the Blender frame (denoise 0.6), since no reference-image input or ID-LoRA is installed for LTX-2.3;
  - **LTX-2.3 at 30 fps,** the timeline's rate; the distilled checkpoint, single stage at 1280×704, with 1080p left to M7;
  - **the dial on S6.3 with one seed,** the Follow held by an attention mask, the lead's drift placed by a swapped last
    keyframe; **route (a)** with the ballroom's existing look; **each shot's own draft audio** in the review.
- **The Follow's reference: s42** of six FLUX.2 [dev] takes (`assets/gen/m4/ref/`), checked by the agent for
  resemblance and guardrails before any video was generated. The human sees all six at the gate and can swap.
- **Recommended to the human: route (b).** It is the only route that keeps the dance, the slot and the cameras while
  looking photographic, with a stable Follow. Route (c) loses the choreography and the Follow's clothes, and route (a)
  reads as CG. The route is the human's to pick at the gate (decisions 4).
- **The dial is widened before the gate.** The first dial (guide 1.0 down to 0.55) shows little but the lead's face
  changing, so a second runs with the guide down to about 0.25 off a stable Follow, the IC-LoRA weakened, a cloned-crowd
  keyframe and a chained take.
- **The subagent's open questions 9–12, answered by the agent:**
  - **9, the canvas-sneaker toe cap:** accepted at video scale for M4; at M5 the Blender figures' sneakers are retextured
    plain, and the plain-shoes line stays in every prompt;
  - **10:** a second, wider dial before the gate (above);
  - **11, S8.4 (c)'s mask-like clones:** too far toward horror. Clones stay ordinary people sharing one face;
  - **12:** the two one-off scripts kept in `scripts/m4/`.
- **M5 items:** the ballroom's scale people that reuse the cast (figs 44 and 17) swapped; her ring composited as a prop;
  the sneakers retextured; the rig extended over chorus 2 and verse 4.

## 36. 2026-11-27 — M4: the second dial shows the drift but not the clones; how to make the late years' artifacts is put to the human (agent; for the M4 gate)

Production log 38.
- **The second dial is kept as the one shown at the gate.** The guide goes 1.0 → 0.7 → 0.45 → 0.25 off a Follow held at
  full strength, and the IC-LoRA 1.0 → 0.6. The lead's face now drifts sooner each step and the hall loosens by 2026,
  while she stays the same woman.
- **LTX-2.3 and FLUX.2 won't make the brief's peak artifacts on their own** (S8: the cloned crowd, merged limbs, a warping
  floor). Decisions 4 expected them "from the model". The options, for the human:
  1. **Stage them in Blender and let route (b) make them photographic:** the 2026 class rendered as one figure (one
     face on everyone but her), the joined hands' meshes merged at the connection, the floor deformed. Controllable and
     on the counts, but the artifacts are designed rather than generated. **The agent's recommendation,** as a
     deviation from decisions 4.
  2. **The brief's other fallback, an older or weaker video model** for the late years, so the artifacts are the
     model's own. Not installed. It costs a download and a new route, and it may lose the slot as the chained take did.
  3. **A masked FLUX.2 inpaint** of each face from one reference face, keyframe by keyframe, for the clones only.
- **The chained fallback** (image-to-video from the last frame) loses the slot and the counts. It's kept only for the
  breakdown's freeze or the final chorus montage, if at all (the subagent's open question 14).

## 37. 2026-11-27 — M4: route (b) carried on; the late years' artifacts staged in Blender, as a test (agent, from human interventions 22; for the M4 gate)

- **Route (b) is the working route** for the look test's next step, on the human's note. The M4 gate stays open: the
  human judges the route and the artifacts on the staged takes.
- **A deviation from decisions 4, being tried:** decisions 4 expected the drift, fused hands and cloned crowd to come
  from the model as the guide eases off. The second dial got the drift that way but not the rest (decisions 36), so
  the peak artifacts are designed in Blender and the model only makes them photographic:
  - **cloned couples with one face** (brief S8): every dancer but the Follow, her lead included, as copies of one couple
    from the people kit (not fig 44, fig 17, Lead 2's own figure or the Follow); whether the cloned follows can share
    the leads' one face without reading as a mask is tested, else two faces;
  - **fused hands at the connection:** each couple's joined hands, hers included, merged into one smooth skin-coloured
    shape over the frames they're joined, nothing that reads as a wound;
  - **a warping floor:** the boards ripple slowly, a few cm, small near the feet. The slot line stays Remotion's and crisp.
- **The drift stays the model's own** (the dial's eased guide and swapped last keyframe, decisions 36), so the arc is
  part generated, part staged. The disclosure will say which (M8).
- **The open risk:** LTX-2.3 keeps the faces its keyframes give it, so the clones have to survive the FLUX.2 restyle of
  the keyframes. Fallbacks tried in order if they don't: a masked restyle at lower denoise on the clones, one restyled
  clone composited, the guide held on the clones' heads.
- **The test:** S8.4 (2026) and S6.3's 2026 melt dial step, each "held" (full guide) and "melt" (the 2026 dial off her),
  plus route (a) of the staged S8.4; at most about 20 FLUX.2 images and 10 LTX-2.3 takes before reporting back.

## 38. 2026-11-27 — M4: the staged artifacts' first pass; a second pass on the hands and the clones' faces (agent, from decisions 37; for the M4 gate)

Production log 39.
- **The staging is kept as the way to the late years' peak artifacts,** pending the human. In S6.3's two-shot it does
  what the model alone wouldn't: one face on the lead clone and a fused shape at her hands, through the whole take.
- **The fused hands are rebuilt.** The 16–18 cm metaball reads as a ball, and close up like a bald doll's head. Next:
  the two hands' own meshes merged where they touch (fingers kept and interleaved, the skin continuous across the
  contact, at the hands' own size), so it reads as hands grown together. Nothing round or head-like.
- **The clones' faces get the head pass** (the subagent's open question 16): one restyled clone face as reference, at
  a higher strength on the heads only. It trades a little sameness for skin, since the waxy CG lead reads as a render
  rather than as generated drift.
- **The video prompt names the class's clothes as well as hers** (open question 17), so the cloned follows stop
  drifting into her blue top and jeans.
- **S8.4 stays on her**, as the cut list has it ("The Follow, the only stable figure, mid-turn") (open question 15).
  The clones are judged on S6.3's two-shot for now. At M5 they're staged in the shots about them (S8.1, S8.3), framed
  close enough for faces to read.
- **The floor is left out of the look test** (open question 18). At M5, a larger warp in the wides (S8.2) with the
  feet's area flat is tried against a 2D warp of the floor in the edit.
- **The donors stay white** (fig 36, and fig 25 tinted red), the subagent's choice so the repeated face doesn't play on
  the "they all look alike" trope. Put to the human with the takes.
- **The second pass:** S6.3 "held" and "melt" with the rebuilt hands and the head pass, and S8.4 "held" for the clothes
  fix. At most 8 FLUX.2 images and 5 LTX-2.3 takes.

## 39. 2026-11-27 — M4: the generated tuck turn mirrored; the facing carried into route (b) (agent, from human interventions 23)

- **The rig stays as accepted.** Its tuck turns are clockwise from above (to her right), as the pattern is danced.
- **The generated turn must turn the way the rig does.** Route (b)'s depth guide carries her silhouette but not which
  way she faces, and LTX-2.3 drew her back where her front is, mirroring the turn in every S8.4 take. Fixes tested on S8.4
  at the "held" settings, one take each:
  1. the video prompt corrected (his left hand, her right; a full turn to her right, clockwise, facing the camera as it
     starts), the depth guide as before;
  2. the corrected prompt with the pose guide (OpenPose-style, already rendered: its left/right colours and face points
     carry the facing) through the union-control IC-LoRA, instead of or alongside depth;
  3. the corrected prompt with depth plus mid-turn keyframes: restyled Blender frames at her front and back (about 1744
     and 1756) as image guides at those frames.
- **The check:** her facing every 3 frames through the turn against route (a), and the class's visible turns. Whichever
  fix gets it right goes into route (b) for every shot with a turn. Every shot's turns are checked against the rig before
  any take goes to the human.
- **Prompts name the lead's hand and the turn's direction** wherever a turn is led, since the model follows the text when
  the guide is ambiguous.

## 40. 2026-11-27 — M4: route (b)'s turn fix, the clones' faces, the fused hands (agent, from decisions 38–39; for the M4 gate)

Production log 40.
- **Every turn in route (b) gets a facing cue** (the subagent's open question 19). The corrected prompt alone left S8.4's
  tuck turn mirrored; the pose guide (T2) and the depth guide with mid-turn keys (T3) both turn her the rig's way.
  - **T3 is the default,** since it keeps the hall's depth and the staging (the clones' bodies, the fused hands):
    - at each turn, the Blender frame where she faces the camera as an image guide at about 0.6. FLUX.2's restyle can
      flip her, as it did at 1740;
    - a restyled key where her back is to the camera;
    - both at those frames.
  - **Two guides at once** (depth and pose) are tried at M5 only if T3 misses a turn.
  - **Every turn is checked** against her facing computed from the rig and camera, before any take goes to the human.
- **The clones' faces** (open question 20): the head pass made the lead clone photographic and one face across the men.
  The cloned follows keep their own faces. Proposed for M5: a second donor photograph, one woman's face for every
  cloned follow, the head pass run on the women as on the men. That makes two faces, one per role, the brief's
  "cloned couples". Put to the human, who may prefer one face on everyone.
- **The fused hands** (open question 21): the merged-mesh clasp is kept. At two-shot distance it's subtle, which suits
  S8, where the clones carry the melt. The brief's peak for hands is S11–S12 ("hand fused to whoever is there"). There,
  at M5, the merge grows further late in the shot, framed so the hands read.

## 41. 2026-11-27 — M4: every generated take checked for the rig's hands and both dancers' facing; the pose guide rejected for turns (agent, from human interventions 24)

- **A standing check before any generated take goes to the human:** `scripts/m4/hand_check.py`, hooked into
  `scripts/m4_review.py`.
  - A 2D whole-body pose estimator with left and right labels reads each take.
  - Its people are matched to the rig's projected skeletons.
  - For the Follow and her lead, the hands at the joined point must be the rig's pair, with no swap partway through a
    pattern.
  - Each dancer's facing must match the rig's (computed from the shoulder line and the shot camera).
  - Disagreements are reported as runs of 4 frames or more, then spot-checked by eye.
  - The two checks go together, because a front/back flip of either dancer swaps his or her left and right.
- **Correction to decisions 40 and production log 40:** the pose guide (T2) turned her the right way but flipped the lead
  to face the camera, so he leads with his right hand. T2 is rejected. **T3 (the depth guide with mid-turn keys) is the
  only fix so far that matches the rig for both dancers;** it stays the default for every turn. Its keys are set for
  both dancers' facing.
- **The estimator** is a new dependency (open-licensed, weights under `models/`, the download logged).

## 42. 2026-11-27 — M4: no take reaches review without passing the hand and facing check; the hands never drift (agent, from decisions 41)

Production log 41.
- **Every turn and whip in route (b) gets Blender facing keys,** as S8.4's T3 had (the subagent's open question 22):
  - at each turn, the Blender frame where she faces the camera as an image guide (about 0.6, unrestyled, since the
    restyle can flip her);
  - a restyled key with her back to the camera;
  - the keys chosen so both dancers' facing is pinned, not hers alone.
- **`scripts/m4/hand_check.py` must pass before any take is reviewed or sent.** A flagged run is checked by eye. If
  it's real, the take is fixed (keys, guide) or retaken, never sent as it is. An estimator error is noted in the
  production log with the frame.
- **A broken hold is over the line, even in the late years** (open question 23). The refrain is "The faces change, the
  hands don't": the drift goes on the faces, and the hands keep the rig's connection, merging at most (S12.3, "her hand
  fused to whoever is there"). Dial v2's 2025 step (her arm stretched out past him, the hold broken at 1481–1492) isn't
  used as the arc's 2025 step. The faces' drift at that setting is kept as the reference.

## 43. 2026-11-28 — The floor's crowd follows the year: packed in 2015, thinning, refilled by clones (human, from human interventions 25–26; for the M4 gate and M5)

- **A deviation from the M3 floor the human accepted** (decisions 8 and 13: the 7-couple class line in every year), at
  the human's direction.
- **The crowd by section**, a starting point to be tuned on the look test:
  - **2015 (S1–S4):** packed. The class line stays as built (7 couples, lanes 2.4 m apart, the rotation unchanged).
    Social couples fill the rest of the floor: slots beside the class's slot ends and in both ends of the hall, lanes
    about 1.6–1.8 m apart, slot ends nearly touching. About 35–40 couples in all. The perimeter busy too: people at the
    tables, at the bar, waiting at the floor's edge and along the mezzanine rail;
  - **S5 (the counter rolls 2019 to 2025):** thinning through the verse, about 35 → 20 → 12 couples;
  - **S6 (2025):** the class and a few others, about 10;
  - **S7 (2026):** the class alone, people leaving (S7.3's dancer with a box);
  - **S8 (melt):** the floor full again, every couple a clone with one face (S8.1, "Cloned couples fill the floor");
  - **S9 and S11:** the clones dance on, freeze (S9.5) and move in unison (S11.7, "the whole floor in unison");
  - **S10 and S12:** later.
- **Floorcraft, from the human's note** ("I had to constantly redirect my partners to avoid collisions"): on the packed
  floor the social couples' slots sit a few degrees off parallel and some run short, and their leads steer: a shorter
  anchor, her sent at an angle, a pattern cut short when the next couple comes close. No body passes through another;
  near misses are part of the look. In the rig this is an M5 item, with the crowd's couples solved and checked like
  the class's. The main couple's accepted dance is left as it is.
- **The look test first** (decisions 37's builder, the M4 subagent):
  - **A, Blender stills:** the 2015 packed floor through S1.2's camera (`wide_entrance`), `mezzanine_down`, `overhead`
    and `slot_mid`, and a year sheet from `wide_entrance` (2015 packed, 2025, 2026 class alone, 2026 clones). The
    crowd is the class's own solved motion copied into the new slots with whole-beat time offsets, some slots turned
    round (rotated, never mirrored, so every hold keeps its hands), dressed as other library people by m4_stage.py's
    transfer. Checked for bodies through bodies across couples. Sent to the human before any GPU time;
  - **B, after A is reviewed:** a 4 s S1.2 clip of the packed floor through route (b), to see whether the model keeps
    40 small couples "nearly clean" in 2015.
- **Costs carried to M5:** the shot cameras on the floor (`slot_mid` and the M4 shots S2.2, S6.3, S8.4) stand where
  the crowd now dances, so each keeps a crew's space or moves, and the Follow's silhouette is re-chosen against a full
  floor; the route (b) takes so far were made on the 7-couple floor and are redone on the crowd.

## 44. 2026-11-28 — The crowd's roles are mixed: women lead, men follow (human, from human interventions 27; for the M4 gate and M5)

- **Every crowded floor but 2026's clones** (2015, the S5 thinning, 2025) casts the social couples' roles by person,
  not by sex:
  - at least one woman leading a man on each floor, placed where S1.2's wide (`wide_entrance`) and the mezzanine view
    see them clearly, not lost at the back;
  - women leading women and men leading men as well, a few of each on the 2015 floor; in all, about one couple in
    six or seven not a man leading a woman, as a starting point;
  - on the 2025 floor (about 10 couples) at least one woman leading a man among the few beside the class.
- **The 2026 clone floor** keeps one couple's look on every lead and every follow (decisions 38): the sameness is the
  artifact.
- **The class stays as accepted at M3** (fig 11 already leads; every follow is a woman). A man following in the class
  means recasting a follow and re-solving the rig, so it's left for the human to ask for.
- **In the look test** the crowd is copies of the class's solved rigs dressed as other library people, carrying the
  source dancer's proportions: a woman leading is dressed onto a lead's rig and a man following onto a follow's, so
  each is matched to a source dancer of similar height and build (bone lengths within about 5%) and checked by eye that
  the body isn't distorted. At M5 the rig solves each pairing on its own figures, so any pairing works there.

## 45. 2026-11-28 — The packed floor's first pass is busy, not packed: a denser floor, realistic heights (agent, from production log 42; for the M4 gate)

Production log 42.
- **Accepted from part A:**
  - the layout's idea (the class line as built, social columns either side, the hall's ends filled), the year arc and
    the mixed-role casting (decisions 44: 5 of 32 social couples, with two women leading men in S1.2's wide);
  - the retarget as the crowd's dressing (each person on their own skeleton, taking the copied rig's rotations), the
    women repeated with tints, and the 2025 few cast afresh: deviations from decisions 43's brief.
- **Sent back, before part B:**
  - **density.** 39 couples at 9.0 m² each, neighbours a median 3.1 m apart, reads busy. The human's floor was one
    where "I had to constantly redirect my partners to avoid collisions". The next pass fills both x positions in every
    side lane instead of alternating, adds couples at the hall's ends, and brings lanes to about 1.5–1.7 m: about
    55–65 couples, about 5–6 m² each, neighbours about 1.5–2 m apart, slot ends nearly touching. A few near misses of
    5–20 cm between bodies are welcome; nothing passes through anything;
  - **heights.** The library runs tall (women to 2.04 m, men to 2.21 m), and 18 crowd dancers were over 10% off their
    rig. Every crowd dancer is scaled uniformly to a plausible adult height for their sex (women about 1.55–1.78 m,
    men about 1.65–1.92 m, a few beyond), as near their rig's as that allows: the holds meet, and part B's feet won't
    slide;
  - **the subagent's open questions 25, 27, 28 and 31:** tints by outfit too; fig 19 into the crowd, repeats kept
    apart in every camera; the 2026 clones retargeted onto the donors' own bodies; fig 46 at table S1 in place of
    fig 47.
- **The first pass goes to the human now** with this note, so they can stop the densifying if 39 couples was what
  they meant.
- **Part B** (a 4 s S1.2 clip through route (b)) follows the denser pass's review. Its copies are checked for
  clearance on every frame of the clip, and their feet for sliding.

## 46. 2026-11-28 — The denser floor accepted; part B, S1.2's packed floor through route (b) (agent, from production log 43; for the M4 gate)

Production log 43.
- **Accepted:** part A2's floor (64 couples, 5.5 m² each, neighbours a median 1.67 m apart, five near misses and
  nothing closer), the heights, the clones on one build, and the subagent's five deviations.
- **Crew spaces are per shot:** each shot keeps only its own camera's space clear (part A2 cleared every shot
  camera's at once, which emptied the floor round the main couple in the overhead).
- **Part B:** a 4 s S1.2 take of the 2015 packed floor through route (b), from `wide_entrance`, the crowd moving:
  - **clearance on every frame:** layout draws scored on their minimum over the clip's 120 frames; where nothing
    clears, a slot slides along its axis or is dropped. A splice into other motion (the subagent's "in-place pattern")
    only if it passes the standing limb-continuity check (no joint jumping more than 6 cm in a frame). The built,
    scaled skeletons are exported for every frame and checked again: 0 pairs under 2 cm;
  - **feet:** a two-bone leg solve each frame to the copy's ankle, the hips' height set once per couple; no planted
    foot sliding more than 1 cm;
  - **route (b) as decisions 42 has it:** Blender facing keys at the main couple's turn in the window, the hand and
    facing check passed before review;
  - **the mixed roles must survive generation.** FLUX and LTX have changed a person's sex before (AI changes 6). The
    prompt names a crowded social floor with women leading men and same-sex couples among the couples, the
    keyframes' denoise is lowered on the mixed-role couples nearest the camera (C0 and the next ones in frame), and the
    take is checked couple by couple for who leads;
  - **2015 "nearly clean":** the take is checked for merged bodies, swapped hands and drifting faces in the crowd, by
    region, with the striped suit watched for a uniform look.
- **The GPU is shared:** checked free of other projects before each run.

## 47. 2026-11-28 — S1.2's packed take: hands, her facing and the room fixed before a third attempt (agent, from production log 44; for the M4 gate)

Production log 44.
- **Both S1.2 takes rejected** (decisions 42): objects in joined hands (lace, a sash, a clutch) in both; her facing
  wrong before the turn in attempt 2. Neither goes to the human.
- **For the next attempts (at most two):**
  - **hands:** the depth guide's range fitted to the crowd (near 3 m, far 18 m), a keyframe every 24 frames, the
    joined hands at 0.4 in the keyframes' denoise map; a pose guide on the hands only if these fail;
  - **her facing:** a turn key at 1720, the Blender frame in her region at 0.6, with the keys at 1744 and 1752;
  - **the room:** the hall's landmarks (the arch and its bulbs, the screen, the frieze, the sconces, the clock, the
    string lights) at about 0.6 in the map, checked against the Blender frame. The hall is the same place in every
    shot;
  - **outfits:** their lightness varied as well as their hue.
- **The main couple in a wide:** where she is under about 120 px and mostly hidden, the hand and facing check gives
  way to a check by eye of what can be seen, with the Blender control beside it. Anything visible that's wrong fails
  the take. In shots where she is the subject the check stands as decisions 42 has it.
- **What part B showed works:** the packed floor holds through generation (couples in place, nobody merging,
  appearing or vanishing), and the two readable mixed-role couples kept their people and who leads.

## 48. 2026-11-28 — S1.2's packed take: edges, then a higher resolution, for the hands (agent, from production log 45; for the M4 gate)

Production log 45.
- **Fixed by part B2:** the room (the hall's landmarks at 0.6 in the keys), the outfits' lightness, her facing
  (her Blender region in every key, keys every 16 frames). These stay.
- **Still failing:** patterned smears in fast joined hands, about 10 px a hand, between keys. Four takes now.
- **Next, at most two attempts:**
  - a canny-edge guide from the Blender frame through the union-control IC-LoRA, in place of depth or beside it;
  - then, if the hands still smear, the two-stage workflow with the spatial upscaler (generated at half size, then
    refined at full size), so the hands get more pixels where they are drawn.
- **Not done:** compositing Blender hands into the take (CG hands in a photographic frame are their own artifact).
- **If both fail,** the packed floor goes to the human as Blender stills and the best take's sheet with the hand
  smears shown, and how far route (b) carries a packed wide becomes a question for the M4 gate.

## 49. 2026-11-28 — The packed wide through route (b) goes to the human; one test for a photographic crowd meanwhile (agent, from production log 46; for the M4 gate)

Production log 46.
- **Six S1.2 takes, none passing.** Route (b) holds the packed floor's layout, the room, the mixed roles and her
  facing, but:
  - fast joined hands, about 10 px, smear in every take (least in `b_s46`, canny and two stages);
  - the crowd keeps the Blender render's game-like look wherever the keyframes protect the bodies, and a freer
    restyle moves the crowd (part B's v1 keys).
- **Put to the human (decisions 48),** with the sheets and the options:
  - **(a)** accept a `b_s46`-like wide for 2015: the crowd's CG look and small hand smears;
  - **(b)** keep trying for a photographic crowd (below);
  - **(c)** restage so no raised or fast two-hand hold falls in the near third of the frame (the layout keeps turn
    patterns out of slots within about 8 m of the camera), alone or with (b);
  - **(d)** S1.2 as a Blender shot graded to match (route (a)'s look), the generated look starting closer in.
- **Meanwhile, one test (the machine otherwise idle; the human can stop it):** (b) with (c). The canny guide holds the
  layout and the hands' shapes, so the keyframes can let the crowd go: the bodies at about 0.85–0.9 in the keys, the
  room's landmarks and the main couple still protected, and the near third restaged. Checked as before, and for the
  crowd's look against the Blender frame.

## 50. 2026-11-28 — Route (b) can't make the packed crowd photographic; a skin-tone check; the restaged floor at b_s46's settings as the human's decision aid (agent, from production log 47; for the M4 gate)

Production log 47.
- **Seven S1.2 takes.** Protecting the bodies in the keyframes keeps the render's game-like look; freeing them makes
  the crowd blurrier, melts overlapping figures and lightens dark skin. Route (b) as built can't make a photographic
  packed crowd at this size (people 50–250 px tall).
- **A standing skin-tone check** for every generated take from now on: each visible person's face and hands against
  the Blender frame, flagged where the skin lightens or darkens past a threshold, checked by eye. A take that changes
  anyone's skin tone fails. Logged as an AI change wherever seen.
- **Kept:** the near-third rule for every packed wide (no raised or fast joined hands within about 8 m of the camera);
  the canny guide and two stages for packed wides.
- **Put to the human:** whether the packed wides may have a crowd that looks like a good render rather than a
  photograph, which decides between:
  - **(a + c)** `b_s46`'s settings on the restaged floor: the crowd render-like, the near hands clean, the far holds
    softly smeared;
  - **(d)** the wides as Blender shots graded to match, with no generation artifacts at all;
  - **a longer search for a photographic crowd** (higher-resolution keyframes in tiles, a different crowd model),
    which would be M5 work.
- **Meanwhile, the (a + c) take is made** (the machine otherwise idle), and goes to the human as a decision aid with
  its defects marked, not as a passing take: the human can't judge a render-like crowd in motion from stills. It must
  pass the skin-tone check.

## 51. 2026-11-28 — The people round the floor protected in the keyframes; the decision aid remade (agent, from production log 48; for the M4 gate)

Production log 48.
- **The skin check stands as built:** each person's face (at least 80 px tall, every 4th frame) against the Blender
  frame, flagged past 0.75 stops and 5 L* (calibrated on `b_s48`'s five lightened faces and `b_s46`'s none), a
  screen whose flags are cleared or confirmed by eye.
- **`b_s50` fails it:** a dark-skinned man by the wall redrawn lighter, a seated man's scalp darker. Both are people
  round the floor whom the keyframes didn't protect.
- **Fix:** the seated and standing people round the floor join the keyframes' people mask at the bodies' value
  (0.6). The take is remade on the same seeds, and goes to the human as decision 50's aid only if the skin check
  passes.

## 52. 2026-11-28 — b_s50p goes to the human as the decision aid, its defects named; the skin check judged by eye too (agent, from production log 49; for the M4 gate)

Production log 49.
- **Sent to the human** (decisions 50): `renders/m4/review/S1.2_crowd_s50p.mp4` (Blender beside the take), its sheet
  and the worst holds, as what route (b) gives a packed wide when the crowd is held in place: render-like, the near
  hands clean, the far holds softly smeared. Not a passing take. Named defects: the man by the wall a shade lighter,
  E03a's follow's head turned away with a smudge, the far holds.
- **The skin check's bar is a screen, not the verdict:** a final take must show nobody's skin lighter or darker by
  eye against the Blender frame, whatever the measure says. The people round the floor go to about 0.45 in the keys
  if that's needed.
- **The question for the human stands** (decisions 50): a render-like crowd in the packed wides ((a + c), or (d)
  Blender graded), or a longer search for a photographic one at M5.

## 53. 2026-11-28 — A render-like packed crowd is out; the options for a photographic one (agent, from human interventions 28; for the M4 gate)

Human interventions 28 answers decisions 50/52: the packed wides may not look like the render. (a + c) and (d) are
out.
- **Why it reads as a render** (the agent, from `renders/m4/crowd/take_b4/m4_crowd_take_s50p.jpg`):
  - the camera: `wide_entrance` is a 17 mm lens (`config/ballroom.json`). At f/2.8 that is in focus from about 1.7 m to
    the stage, so all 128 dancers are sharp, as in a game camera. A real night-time hall shot has a longer lens, a
    shallow focus, haze round the bulbs, and grain;
  - the light and surfaces: even fill, matte skin and knits, hair like a helmet;
  - the people are small: most heads are 10–25 px in the 1280 × 704 take. The models can't draw a believable face or
    hand that small. Held in place (keys at 0.6) they copy the render; freed (0.85) they melt and lighten dark skin
    (decisions 50);
  - the motion: 64 couples copy 7 class couples' motion, so the same patterns repeat around the floor (M5 solves the
    crowd in the rig).
- **Options put to the human:**
  1. shoot it like a camera would, in Blender: a longer lens, the focus on the main couple, haze, directional light,
     grain;
  2. keyframes made in tiles, so FLUX draws people 3–4 times larger, freer, each person's skin tone named;
  3. video in tiles as well;
  4. a different video model for the crowd;
  5. let the model invent the crowd. Not recommended: the dancing, roles and skin tones would be out of control.
- **Recommended:** 1 + 2, tested first as stills at the turn key (1720) beside b_s50p, then one take. The motion fix
  stays at M5 whatever is chosen.

## 54. 2026-11-28 — Part C: stills of a camera-real shot and tiled keyframes at the turn key (agent, from human interventions 29; for the M4 gate)

Briefed to the look test's builder, on the restaged floor (take_b4), at S1.2's turn key (frame 1720). Stills only,
about 3 GPU hours.
- **The camera (option 1):** one or two framings that a crew would shoot on a dim floor:
  - a longer lens (24–35 mm), from the entrance or a corner, or down from the mezzanine;
  - focus on the main couple at a fast aperture (about f/1.4–2), with motion blur;
  - haze in the hall's light, practical light with falloff, grain added last.
  The shot must keep the brief's S1.2 (a wide of couples social dancing; the clock at 9:00), the arch, a full floor,
  and the main couple in view (occlusion ≤ 0.1).
- **Tiled keys (option 2):** FLUX.2 restyles the Blender frame rendered at twice the size, in overlapping tiles, freer on
  bodies. Each tile's prompt names its people's skin tone, hair and clothes, and their roles. Seams run between people,
  never through one.
- **The comparison:** the cells that separate the two effects, beside Blender and b_s50p's key, with close crops of near,
  middle and far faces and of joined hands. The skin check runs on every person, judged by eye too.
- **Not in this test:** video, and keeping faces the same from one key to the next (FLUX.2's reference images, if the
  stills pass).

## 55. 2026-11-28 — Part C reviewed; one more stills test, FLUX.2's edit mode, before the question goes back to the human (agent, from production log 50; for the M4 gate)

Production log 50.
- **Neither of decisions 53's two options makes the people photographic.** The camera-real shot fixes the room, not
  the people. Tiled keys started from the render copy it up to about 0.5 effective, and by 0.75 they replace people
  and their skin tones.
- **Kept from part C:**
  - the camera-real look for the hall (`crowd.probe_c.look`), `balcony_28` the better framing;
  - the per-tile prompts that name each person;
  - the people-whole compositing.
- **Part C2:** FLUX.2 in edit mode on a few tiles, on `wide_entrance` and `balcony_28` at 2×. The Blender tile goes in
  as a reference image, with the instruction to make it a real photograph of the same people in the same places.
  Two variants:
  - drawn from empty noise;
  - the reference and the render's own picture together, at an effective 0.75.

  The test checks three things:
  - whether it reads as a photograph;
  - whether every person stays in place (measured against the people mattes) and stays themselves;
  - whether skin tones hold, by the skin check and by eye.

  About 45 GPU minutes, the tiles looked at raw before any compositing.
- **Then:** if C2's tiles read as photographs and hold the people, a composited key goes to the human with the
  camera-real look. If not, open question 57 goes to the human: a different model, or a camera-real Blender wide with
  render-like people.

## 56. 2026-11-28 — FLUX.2 can draw a photographic floor but not ours; open question 57 goes to the human with a structure-controlled FLUX.2 as the recommended test (agent, from production log 51; for the M4 gate)

Production log 51.
- **What FLUX.2 does:** from noise (V1) it draws a photograph of someone else's dance; from the render (V2) it returns
  the render; told to change nothing (V1L) it gives clean CG and pastes in the reference person. Nothing installed
  draws our crowd photographically.
- **Options to the human (open question 57):**
  1. **A camera-real Blender wide,** render-like people, available now:
     - `balcony_28`'s room look, the people soft and dim in the haze;
     - mixed-role couples restaged into its view.
  2. **FLUX.2 drawing from noise under a structure control** (FLUX.2-dev-Fun-Controlnet-Union: depth, edges and pose
     from the Blender build):
     - **Install:** the checkpoint and a community node pack in the shared `~/ComfyUI`, its code read first;
     - **Test:** stills on part C's tiles, the per-person list, the skin check and by eye, about half a day;
     - **Risks:** skin (V1 changed 12–18 people a tile), and the same people from key to key;
     - **Recommended:** time-boxed, with 1 as the fallback.
  3. **The model's own crowd round a controlled main couple:** photographic, but the crowd won't dance West Coast
     Swing, and the roles and skin tones would be out of control. Not recommended.

## 57. 2026-11-28 — Part D: FLUX.2 under the Fun ControlNet Union on the tiles (agent, from human interventions 30; for the M4 gate)

- **No native support:** ComfyUI v0.42.1 has native Fun ControlNets for Qwen-Image, Z-Image and Wan, not for FLUX.2.
- **Of the two community node packs, the smaller one is chosen:**
  - **Which:** `bryanmcguire/comfyui-flux2fun-controlnet`, pinned at commit bb99208 (2026-08-29): 1,173 lines of
    Python, no dependencies beyond ComfyUI.
  - **Read in quarantine before install:**
    - no network, shell, eval or pickle calls;
    - the weights load through `comfy.utils.load_torch_file` (safetensors);
    - it patches `Flux.forward_orig` only while one of its own sampling runs lasts, restores it after, and refuses to
      patch if ComfyUI's signature has drifted.
  - **Not chosen:** `Damkohler/JLC-Flux2-ControlNet` is about 11,000 lines with front-end scripts, too much to read for a
    test.
- **The weights:** `alibaba-pai/FLUX.2-dev-Fun-Controlnet-Union`, the 2602 checkpoint (8.2 GB, the later of the two),
  into `~/ComfyUI/models/controlnet/`. The licence is non-commercial, as FLUX.2 [dev]'s is (decisions 2: the video is
  CC BY-NC-SA).
- **Part D:** stills on part C's tiles, `wide_entrance` and `balcony_28` at 2×:
  - drawn from empty noise under depth, edges and pose from the Blender build;
  - the per-person prompts;
  - the main couple and the room's landmarks handled as the builder finds safest.

  Judged by:
  - does it read as a photograph?
  - is every person in place and themselves, and are the roles kept?
  - skin, by the check and by eye on every dark-skinned face;
  - her facing, and plain hands.

  About half a day; the camera-real Blender wide is the fallback.

## 58. 2026-11-28 — Structure control gives photographs in place; colour tied to place next, inside part D's time box (agent, from production log 52; for the M4 gate)

Production log 52.
- **What works:** FLUX.2 from noise under depth or edges (with pose) draws photographic people in our places and
  holds.
- **What fails:** who they are (skin tones flip both ways), the hall, and the light. Nothing ties colour to a place.
- **Part D2,** in the hour left of part D's three: tie colour to place without carrying the render's CG texture.
  - **E1:** start from the Blender tile low-passed so faces and clothes are patches of colour, with no CG detail. Use
    high denoise (about 0.85 and 0.92) under depth (D2's control), or pose with depth (D4's).
  - **E2:** from empty noise under the node pack's tile mode, with the same blurred colour tile, chained with depth.
  - Measured as part D. Skin tone, the hall and the light should now hold. The question is whether the render's look
    comes back with its colours.
- **Then:**
  - **If E1 or E2 holds people, skin and hall and still reads as a photograph:** the full key and the identity probe at
    1736, as part D's brief.
  - **If not:** the human chooses between per-person generation (regional prompts, or one-person tiles) and decisions
    56's option 1.

## 59. 2026-11-28 — The blurred colour source works where it can be read; part D3 fixes the source, inside part D's three hours (agent, from production log 53; for the M4 gate)

Production log 53.
- **Under depth control, a blurred Blender tile as the init at 0.92 gives:**
  - a dim, warm photograph;
  - the near dancers as themselves;
  - with the landmarks held (E1H), the screen.
- **What still fails:** the hazed balcony view, the far rows and the room are recast, because the source there is a
  brown wash.
- **Part D3, about 45 GPU minutes** (part D and D2 used about 2 h 10 of the 3 h box):
  - **A clean colour source:** the same camera rendered without haze or defocus, each person's face and skin painted
    with their own tone from the skin ID render, then blurred.
  - **The hall:** E1H's held landmarks on every tile that has them.
  - **The far rows:** rendered closer up (a 4× region), so far heads are big enough to keep their colour.
  - **balcony_28's haze and defocus** go back after generation, from Blender's depth, if the stills pass.
  - **If the tiles pass:** a full key for wide_entrance, and the identity probe at 1736.
  - **If not:** the human chooses between per-person generation and decisions 56's option 1. Option 1 now has a
    third choice beside it: this method on the near and middle floor only, with the far rows soft or render-like.

## 60. 2026-11-28 — Part D's three hours are spent; the route's state and the next decision go to the human (agent, from production log 54; for the M4 gate)

Production log 54. Parts D–D3 used about 2 h 40 of the 3 h box.
- **Solved in stills:**
  - photographic people in our places and holds (depth control from noise);
  - the hall's dim, warm light (a blurred colour source);
  - our own room (held landmarks);
  - the same people from key to key (the previous key as a reference).
- **Not solved:**
  - **The right person at each place.** Tone and sex follow the seed for most people beyond the front row.
  - **The far rows.**
  - **Video.** The photographs come from tiles at 3.5 times the take's scale, and LTX-2.3 draws the whole frame at
    1280 × 704.
- **Options put to the human:**
  1. **Go on,** with the decisive test first: LTX-2.3 between two chained photographic keys on one tile, about a second
     of video. If it holds the look and the people, build the tiled key chain:
     - per-person seed choice or a skin hold for the first key;
     - LTX per tile;
     - the far rows soft.
     About 1–2 GPU hours for the test; days for the build, with real risk.
  2. **The camera-real Blender wide** (decisions 56's option 1), render-like people soft in the haze. Optionally with the
     generated stage end, if it can be matched without the people looking pasted in.
- **Recommended:** the one-tile LTX test, because it decides whether the build is worth starting.

## 61. 2026-11-28 — Part E: LTX-2.3 between chained photographic keys on one tile (agent, from human interventions 31; for the M4 gate)

- **The tile:** wide_entrance t12 (the near dancers), frames 1720–1752 (33 frames, about 1.4 s).
- **The keys:** part D3's E1H keys, seed 57:
  - 1720;
  - 1736, with 1720 as its reference;
  - 1752, a new key with 1736 as its reference.
- **The video:** LTX-2.3 at the tile's own scale (two stages, as route (b)), under the tile's Blender depth (or edges)
  through the union IC-LoRA, two seeds.
- **Judged against the keys, not Blender.** Getting the first key's people right is a separate problem (decisions 60):
  - does the clip read as photographic footage between the keys?
  - does each near person stay the same person, with the same skin tone, frame by frame?
  - are the joined hands plain?
  - does the motion follow the rig?
- **Then:** if it holds, the tiled build is planned for the human. If not, decisions 56's option 1. About 1–2 GPU
  hours.

## 62. 2026-11-28 — Part E2: how long LTX carries the people from one key, before the question goes to the human (agent, from production log 55; for the M4 gate)

Production log 55.
- **What part E showed:** between two good keys, LTX-2.3 makes photographic footage of our near dancers. The third key
  ghosts when drawn with a reference and recasts people without one.
- **The question left:** does LTX need a key chain at all? Part E2 inside part E's two hours (part E used about 10
  ComfyUI minutes):
  - takes from the 1720 key alone, under the tile's depth guide, over 33 frames (1720–1752) and 65 frames (1720–1784);
  - two seeds each.
- **Then the human chooses:**
  - **If LTX holds the people for 65 frames from one key,** the remaining problems for a build are:
    - the right person at each place in that first key;
    - seams between tiles in motion;
    - the Follow's own tile.
  - **If it doesn't,** the key-chain fixes are research for M5, and the packed wides take decisions 56's option 1 now.

## 63. 2026-11-28 — The photographic crowd is research, not production yet; the packed wides' choice goes to the human (agent, from production log 56; for the M4 gate)

Production log 56; parts C–E2 (production log 50–56).
- **Shown:** FLUX.2 under depth control, with a blurred colour source and held landmarks, then LTX-2.3 at tile scale,
  makes photographic footage of our near dancers in the hall's light.
- **Not solved:**
  - the right person at each place beyond the front row;
  - the middle rows past about 16 frames (the key chain ghosts or recasts);
  - tile seams in motion.
- **Options put to the human:**
  1. **At the M4 gate, the packed wides as the camera-real Blender shot,** a stand-in and not the final look (decisions
     56's option 1). The photographic crowd goes on as M5 research on the M5 floor:
     - a key chain that doesn't ghost (a reference warped to the new positions, or per-person reference crops);
     - a seed screen for the first key;
     - a tighter, one-tile framing of S1.2, about 50 mm, keeping the clock, the screen and the arch.
     **Recommended:** M5 re-solves the crowd and re-chooses the cameras, so a take built now would be redone.
  2. **Keep searching now on S1.2:** the key-chain fix and the one-tile framing next. Days, with real risk.

## 64. 2026-11-28 — S1.2's packed wide as a camera-real Blender take, a stand-in; the fact checks alongside (agent, from human interventions 32; for the M4 gate)

- **The stand-in:** S1.2's packed wide rendered in Blender as a real camera would film it (decisions 56's option 1;
  part C's look). It stands in at the M4 gate and in the M5 animatic until the photographic crowd works.
- **The framing: `balcony_28`** (open question 58).
  - **Why:** from the balcony the people are small, soft and dim in the haze, so they read least like a render. The
    hall is at its best: haze, haloed bulbs, dark corners, the floor falling out of focus.
  - **Its fault fixed:** the camera nudged so no near bulb sits on the main couple or a mixed-role couple at any frame
    of the take. The near strand may stay as foreground.
  - **Left out:** `floor_28` brings the near people up close, where they read as figures, and needs W00a moved.
    `wide_entrance`, the cut list's camera, keeps everything sharp at 17 mm.
- **Roles (decisions 44):** at least one woman leading a man and one same-sex couple clearly readable in this view.
  Couples already in view are re-dressed (heights checked; rotated, never mirrored).
- **The take:**
  - S1.2c's window, 1696–1816, at 1280×704, the same as the other takes;
  - part C's look (`crowd.probe_c.look`), motion blur at shutter 0.5, grain after the render.
- **The checks:**
  - the main couple not hidden at any frame (measured from the skeletons);
  - the clock reads 9:00;
  - no body through another in view;
  - the mixed-role couples readable;
  - by eye at full and half speed.
  Skin and hands are Blender's own, since nothing is generated, so the skin and hand checks don't apply.
- **The other packed wides** (S8.2, S11.7) take the same look in the M5 animatic, on the M5 floor.
- **Alongside, on the CPU:** the five "Verify" rows of the fact card against primary sources (M6), and Microsoft's
  final outage report against F11's "a day, a night" (M1). The plan runs these alongside M2–M5. A finding that
  changes a lyric or a caption goes to the human.
- **Then:** the M4 gate put together for the human, with the stand-in.

## 65. 2026-11-28 — The fact card's open rows checked; the changes the human decides (agent, from production log 57; for the M6 gate)

Production log 57.
- **Decided by the agent:**
  - **The wording changes** proposed for F4, F7, F9, F10, F11, F14 and F15 are accepted. Their primary sources replace
    the brief's secondary ones (open question 7): Microsoft's archived support page, Challenger's own reports, INTOO's
    release, AP, NPR and Reuters, Ballotpedia, Forrester and Verasight. They go into the brief's fact card once the
    human answers the questions below. Until then the brief is unchanged.
  - **F11 is ready on the preliminary report.** Its window and "nine days on" hold, and the card says the outage was
    mostly email. The card cites Microsoft's report by its IDs, never the third-party repost (open question 8).
  - **"A day, a night" is what the take sings** (human interventions 7). That isn't a lyric question. It gets a
    listen in the final master (M8).
  - **The audit prompt** is filed as `log/audits/prompt.md`. It names the influence, because it quotes the end card.
    The rule against band names covers what goes into generation and the lyrics, not a review of the finished plan.
  - **F10's count is unofficial.** It is rechecked before release (open question 6). Nothing on screen depends on it.
- **For the human:**
  1. **F9's "March, twelve strangers in L.A. / Said you should've warned the kids":** the jury had 12, and the vote was
     10–2.
     - **Recommended: keep the line.** A verdict is the jury's, and the card says 10–2.
     - The line is due a repaint anyway ("March, twelve" is heard as a date; human interventions 7). The other
       wordings were "ten strangers" (also heard as a date) and "a jury".
  2. **The disclosure (end card and description):** add that Microsoft committed up to $5 billion to Anthropic in
     November 2025, that Claude is offered in Microsoft's Copilot products (Verse 2's "stranger"), and that Google and
     Amazon invest in Anthropic. **Recommended:** the series discloses who has a stake, and Microsoft and Google are
     both in the song.
  3. **F7 on the end card:** "The Harris Poll with INTOO, 2026 (7 in 10)" becomes "The Harris Poll for INTOO, Nov 2025
     (7 in 10)". The survey was fielded in November 2025. "7 in 10" stays: it is the usual rounding of 69%.
  4. **The auditors:** Copilot, ChatGPT, Gemini, Grok and an open-weights model, as in the series. **Recommended:**
     add Meta AI, since Meta is F9's main defendant.
  5. **F11:** read Microsoft's final report (Nov 20) in the admin center and confirm the window (Nov 12, 4:20 PM UTC to
     Nov 13, 4:10 PM UTC).
  6. **F15:** the poll is verified. Keep the optional "I want half" tag? (The brief's checklist.)

## 66. 2026-11-28 — The balcony stand-in accepted for the M4 gate; the gate's takes skin-checked before the human picks (agent, from production log 58; for the M4 gate)

Production log 58.
- **S1.2's stand-in is `take_f`:** the camera-real Blender wide from `balcony_28b`, at 30 fps like every take. It goes
  to the human with the M4 gate. Open questions 72–75 are closed as in production log 58's review.
- **Before the gate, the takes it rests on get the skin check.** That check is standing since decisions 50, and these
  takes were made before it existed:
  - S2.2 `b_s41`;
  - S6.3 `b_s41` and the second dial's steps;
  - S6.3 staged v3, "held" and "melt";
  - S8.4 T3.
  A take that changed anyone's skin tone is named at the gate as failing, with what it changed.
- **The gate reel:** one video, in year order, of the takes the human chooses on, each captioned with its route, its
  settings and its checks:
  - S1.2's stand-in;
  - S2.2;
  - S6.3 and the dial;
  - S6.3 staged;
  - S8.4 T3.
  The packed floor came later than these takes: S2.2, S6.3 and S8.4 were made on the 7-couple floor and are redone on
  the full floor at M5.

## 67. 2026-11-28 — The M4 gate goes to the human; dark skin in view in every shot from M5 (agent, from production log 59; for the M4 gate)

Production log 59.
- **The gate's takes pass the skin check,** with no skin tone changed. But the check could not test dark skin: no
  dark-skinned dancer is in view in S2.2, S6.3 or S8.4 (open question 77).
  - **From M5, every shot with dancers keeps at least one dark-skinned dancer in view,** staged or framed for it, so
    the screen shows a mixed floor and the check is tested.
  - **Put to the human: recast the class (7 couples) more mixed, leads included.** Only two of its 14 dancers are
    dark-skinned, and every lead seen so far is white. It's a dressing change through m4_stage's transfer, and the
    dance doesn't change. **Recommended.**
- **Dial v2's 2025 step** stays in the reel, captioned as failing the hand check (open question 76). It is decisions
  42's reference for how far the faces drift at that setting, not the arc's 2025 step. That step is remade at M5 with
  the hold kept.
- **The measure on mid shots** (open question 78): at M5, the faces' offset is taken against the take's own nearby
  faces rather than the whole frame, and faces covered in the take are skipped. The by-eye pass stays.
- **The dial in the reel** plays one step after another (open question 79). The side-by-side version is
  `renders/m4/review/dial_v2.mp4`.
- **The M4 gate goes to the human now,** with the reel (`renders/m4/review/m4_gate.mp4`) and the choices still open:
  - the route;
  - the artifact arc;
  - the stand-in;
  - one clone face or two;
  - the white donors;
  - the class's casting;
  - the tuck turn's timing (open question 47);
  - the Follow's reference (s42).

## 68. 2026-11-28 — M4 closed; M5 planned and begun (agent, from human interventions 33)

- **The M4 gate's outcome:** route (b) with mid-turn keys for turns and the standing hand, facing and skin checks;
  the artifact arc (the drift from the eased guide, the 2026 peak staged in Blender and made photographic, the
  disclosure saying which); the packed wides (S1.2, S8.2, S11.7) as camera-real Blender until a photographic crowd
  works; two clone faces, one per role, from white donors; the Follow s42.
- **A standing rule for the dance (human interventions 33):** where timing and geometry trade, timing gives. A late
  step or turn is better than limbs through each other or a movement that would hurt a real dancer. Every round from
  now on is judged that way.
- **M6, decisions 65's recommendations taken:** the brief's fact card gets the new wording and primary sources; the
  disclosure gains Microsoft's investment, Claude in Copilot, and Google's and Amazon's stakes; the end card's poll
  date becomes Nov 2025; Meta AI joins the auditors. F11 (the final report) and F15 (the tag) wait on the human.
- **M5, in stages:**
  1. **The rig.**
     - Round 24: every tuck turn on round 15's timing with its legs apart, its arm contacts re-solved (the rig's
       open question 75), the rest of round 23 unchanged.
     - Alongside, the class recast more mixed through m4_stage's dressing transfer:
       - the bodies and the dance unchanged;
       - leads included, Lead 1 and Lead 2 still alike (S3.4);
       - the Follow unchanged;
       - at least one dark-skinned dancer in view in each shot.
     - Then the rig extended over the whole song from the cut list, a sequence plan first. The crowd by year
       (decisions 43) is solved with floorcraft, and the clones are staged from S8.
  2. **The cameras** for all 75 shots on the full floor: crew spaces, the Follow's silhouette, a dark-skinned dancer
     and the mixed-role couples in view.
  3. **A Blender animatic** of every shot at 540p, cut to the draft with the overlays, for the human to see the cut,
     the counts and the cameras before any generation.
  4. **Route (b) at 540p** for every shot, with the artifacts at their planned level and the standing checks. The
     packed wides stay camera-real Blender.
  5. **Alongside, the photographic crowd's research** on the M5 floor (decisions 63).
  Then the M5 gate: the human approves the cut.

## 69. 2026-11-28 — The class recast with new library people built to fit; Lead 1 and Lead 2 kept (agent, from production log 61; for M5)

Production log 61.
- **Lead 1 and Lead 2 stay as they are** (figs 18 and 44, in their suits). S3.4's likeness, the M4 references and the
  route (b) prompts are unchanged.
  - **Why:** they carry the partner's most sinister beats: the camera, the ring, the murmur in her ear. Casting only
    that pair dark-skinned, opposite the white Follow, would play into an old trope.
  - The human can overrule.
- **The mix goes across the other partners and the class:**
  - three of the other five leads dark-skinned, lane 4's woman leading among them, spread over Partners 3–5 and the
    S11 montage so no grievance maps to one look;
  - one or two more dark-skinned follows besides 21 and 9;
  - about 6–7 of the 14 in all.
- **New library people, not old donors:**
  - each recast dancer is a new MPFB person (`blender/ep/make_figures.py`'s `build_person`) built on the recast body's
    own measures, so the bones fit within a percent or two and the rig's solve stands;
  - African (or mixed) race and skin;
  - ages spread from about 25 to 60;
  - the body's own outfit, so the class keeps its look;
  - MakeHuman's generic faces, as the rest of the library;
  - added to the library as new figures, used only in the class (left out of the crowd's pool), each checked by eye
    for a distorted body.
- **In view:** every shot keeps a dark-skinned dancer in view (decisions 67), except where everyone but the Follow is a
  clone (S8 on). The white clone floor is the artifact, and the human kept its donors (human interventions 33).
- **Part 1's other open questions:**
  - 3: the partners stay provisional until the sequence plan;
  - 4: a new figure rather than fig 41;
  - 7: the M5 crowd's pool leaves out the class's people and the swapped-in scale people.

## 70. 2026-11-28 — The class's working cast: five new people, 7 of 14 dark-skinned (agent, from production log 62; for M5)

Production log 62.
- **Taken as M5's working cast:** figs 48–51 and 53, through the dressing transfer (`config/m5_cast.json`). The human
  can overrule from the sheets now, or at the animatic.
- **Lanes 1 and 5 lead, with lane 4's woman** (question 8).
  - Lane 1 is Partner 3, the Follow's partner from S6.1 to S10.
  - The ear beats (S2.5, S4.7, S6.9, S7.2, S11.8) fall on Lead 1 and Lead 2 (white), Partner 3 (dark) and the
    montage. That spreads them, so the sinister intimacy isn't tied to one look.
  - Partner 4 stays white: S7.3's "Brother's got a cardboard box" isn't put on the one dark-skinned man walking out.
  - The partners are provisional. When the sequence plan assigns them, it checks that the ear beats stay spread.
- **Seven of 14** (question 9).
- **The transfer, not the class's own figures** (question 10). It fits within 2.2%. Revisit only if the whole-song
  rig's contact checks need it.
- **Hair** (question 11): MakeHuman's few assets are accepted for the stand-ins. Route (b) restyles them. A hair pass
  only if the animatic shows a problem.
- **The skin check stands** for what route (b) puts on screen (question 12).
- **The S6.3 and S8.4 gaps** (76% and 97% of frames with a dark-skinned dancer in view) are today's cameras. M5's
  cameras are checked against decisions 67's rule.

## 71. 2026-11-28 — The whole-song sequence plan taken; chorus 1's count cards and the held push go to the human (agent, from production log 63; for M5)

Production log 63.
- **Taken:** `config/m5_sequence.json` is the plan the rig is extended from, after round 24.
  - The accepted bars 5–24 stay; the plan joins them at beat 96.
  - The solves: one continuous solve from beat 16 to the freeze (both rotations inside), the freeze held, the final
    chorus solved fresh with six montage variants, and the door scene on its own clock.
  - Extending the horizon rebuilds the footwork cache. Beats 16–95 must come out unchanged (the joints diffed) before
    anything new is reviewed.
  - The rig's `main_restart_beat` must become per rotation, or rotation 2 loses the class's offsets.
- **To the human:**
  - **Question 13:** re-plan chorus 1's first push as the held push, so its count cards are true? It reopens accepted
    bars 19–24. Recommended, after round 24.
  - **Question 14:** the held sugar push as the chorus. It's six counts over ten beats, danced to the sung counts: a
    two-beat reel into the compression, "Sugar" on the tap 3, "push" on 4, "Five and six" on the anchor. Recommended.
    The other way is plain pushes, with the cards moved off the sung words (against decisions 6).
  - Until they answer, the plan keeps chorus 1 as accepted and uses the held push from chorus 2 on.
- **Taken by the agent; the human can overrule:**
  - **Question 15:** S11.8 tries the lean to her ear in the outro's held push, falling back to a fifth whip.
  - **Question 16:** Partner 5 is the lead clone's face on her lead from S8. Lane 6's lead is a montage lead only. This
    also keeps the AI off the one Asian-featured lead.
  - **Question 17:** the S11 montage as real variants (the Follow in each lane), with the class's own faces drifting.
    Lanes 4 and 5 and the woman leading are seen.
  - **Question 18:** S6.9 framed lips-only, his face out of frame as in S4.7.
  - **Question 19:** the door scene on its own clock, as S1.3 is. The third dancer is half transparent, as the brief
    has him.
  - **Question 20:** the accepted span's small misses are left to the cameras and the edit. S2.7's cut into S2.8
    (round 24's late turn) is looked at when the cameras are chosen.
  - **Question 21:** Partner 4's follow stays on the floor alone until S8.1.

## 72. 2026-11-28 — The photographic crowd parked; the skin check fixed and route (b) tested on the M5 cast before anything else is generated (agent, from production log 64; for M5)

Production log 64; AI changes 22.
- **The packed wides stay camera-real Blender for M5** (decisions 64).
  - The photographic crowd research is parked. The model draws an older, whiter crowd on every seed and lightens most
    dark-skinned dancers, and no prompt or hold tried fixed it.
  - The warped key chain is kept as the identity method if it's taken up again. Its questions 1, 3 and 4 wait with it.
- **The same bias puts route (b) at risk.** The class is now 7 of 14 dark-skinned, and decisions 67 wants one in view
  in every shot. Route (b) restyles every face with the same FLUX.2 and LTX-2.3, and part B4 already saw it lighten
  dark skin. So next, before the cameras and the animatic:
  1. **The skin check fixed** (question 2):
     - the grade estimated from what isn't skin (the held room: walls, floor, screen), not from the faces' median;
     - each face's shift reported absolute and against the grade;
     - the order of the faces' tones kept, dark against light;
     - recalibrated: it must still flag part B4's b_s48 and pass b_s46, and must flag this research's lightened faces.
  2. **The ID pass fixed** (question 5): a recast dancer is checked against the person they're dressed as, never the
     hidden body.
  3. **Route (b) on the M5 cast:**
     - S2.2 (lead4, lead5 and follow4 in view in every frame) and S6.3, at M4's settings;
     - measured with the fixed check;
     - if it lightens anyone, the levers tried and ranked, model-side first.
     This is a GPU job; nothing else needs the GPU now.
- **The human sees the contact sheet** as evidence of the whitening, labelled a failed test. It is not offered as a
  take.

## 73. 2026-11-28 — Rig round 24 taken: the tuck turn late, its legs apart and its arms clear (agent, from production log 65; for M5)

Production log 65. The human's choice at the M4 gate (human interventions 33: late timing over impossible geometry) is
in the rig.
- **Proposals 126–132 accepted.** These are the tuck turn on round 15's timing and the pieces it needed:
  - the near-equal couples' held way back off;
  - her lag kept on &5 and 6;
  - her step of 4;
  - the hand down after she is round;
  - lead1's two whips' step of 2.
  133 (the review tooling) and 134 (the pieces tried, off) are recorded.
- **Question 85:** the eight tuck turns 0.1–0.15 beat sooner than round 15 are within "round 15's timing". The lag that
  costs it keeps her shoulder clear.
- **Question 86:** follow6's release 0.20 beat before her walk is accepted.
- **Question 87:** chorus 1's whip at 72 is fixed in the whole-song extension, as a whip entry after a tuck turn for
  every couple, not another per-couple piece. The extension adds whips after tuck turns, and chorus 1 may be re-planned
  (decisions 71).
- **Question 88:** the small misses are accepted: held hands at 1.31 and 1.33 m/s, ankle jumps 242, the pelvis drop at
  its 5.8 cm limit, the tuck's anchor at 4.4 cm.
- **Next for the rig:** the whole-song extension from `config/m5_sequence.json` (decisions 71).
  - It starts with the horizon extended and beats 16–95's joints diffed against round 24. They must come out unchanged.
  - `main_restart_beat` becomes per rotation.
  - The four new whips, the held sugar push, the door walk, the clones' unison and the freezes follow.

## 74. 2026-11-28 — Route (b) on the M5 cast: every class dancer described in every keyframe prompt; S2.2's lead4 not yet held; the selective hold ruled out; the skin check v2 taken (agent, from production log 66; for M5)

Production log 66; AI changes 23. Decisions 72's test, answered: **route (b) as M4 has it recasts the class white.**
FLUX.2's keys draw every class dancer in view as a white person, and LTX-2.3 keeps it.
- **The skin check v2 is the standing check** (decisions 50, 72):
  - the grade from everything that isn't skin, not the held room alone, because in these dim halls the room never
    reaches the faces' tones (a change from decisions 72's plan);
  - a face flagged on the smaller of its absolute and graded shifts, when they agree;
  - the order and drawn-light rules;
  - the ID pass on the meshes that render.
  - **Question 4:** the six new gate flags are cleared by eye. The check is a screen; the eye judges.
  - **Question 5:** where the take draws hair or a smear over a face, the eye stays the judge (decisions 52). No face
    detector for now.
  - **Question 6:** the 0.4-stop lightening bar isn't taken.
    - The one miss it would catch, b_s50's man by the wall, is a light-skinned man drawn as another, lighter man. That
      is identity drift, which the eye already judges, not the whitening the check is for.
    - b_s46 would then fail on a light-skinned face lit a shade brighter.
  - **Question 7:** `crowd_photo.still_checks` gets the same fix when the crowd research resumes.
- **desc2 is route (b)'s standing practice from M5 on** (question 1).
  - Every keyframe prompt describes each class dancer in view as Blender shows them: skin, age, hair, clothes, where
    they are, couples as couples, and who leads.
  - The check and the eye go on every dark-skinned dancer in every take.
  - "Mixed heritage" drew follow4 light-brown. A description says what Blender shows, not a backstory.
- **Route (b) is not yet cleared for M5's class shots.**
  - S2.2's lead4 is drawn white for the first 1.1 s on one seed pair and 3 s on the other.
  - On the second pair the last key draws her as a young man, so lane 4's woman-leads-woman couple is lost
    (decisions 44).
- **Next: lead4's follow-up test on S2.2** (question 2). It needs no new Blender build, since the footwork cache is
  the rig's until round 25 lands:
  1. a screen of desc2's first and last keys on new seeds, judged at the key, where it's cheap;
  2. the same with her hair darkened in the keys' source frames, as a 2D stand-in for the cast's hair pass (decisions
     70, question 11);
  3. the best key pair of each to LTX, judged by the check and the eye, the mixed roles included.
  - If darker hair holds her, the cast's hair pass is made at the next build.
  - If a seed screen holds her, screening keys for every dark-skinned dancer and the mixed-role couples becomes part
    of route (b).
  - If neither does, the cameras' rule takes it: a key mustn't see a dark-skinned dancer only from behind (decisions
    67's cameras).
- **Holding only the dark-skinned dancers, in the keys or by reference, is ruled out** (question 3).
  - It keeps their skin, but leaves only them looking rendered beside photographic white dancers. That is unequal
    treatment on screen.
  - A hold on the whole class isn't taken now: it would give up route (b)'s look in every shot to fix one dancer.
- **The tone restore is kept, for a dancer the take kept whose tone drifted** (question 8).
  - It is never used on a recast: it would paint a white face dark.
  - Every use goes in `ai_changes` and is named to the human.
- **Question 9:** the keys light the hall much brighter than Blender. That goes to the M5 look pass.
- **The human sees** the lever sheet and the lead agent's crops as evidence of the whitening and of desc2, labelled a
  test. No take is offered.

## 75. 2026-11-29 — Rig round 25 taken as the base: the rig reads the whole-song plan through beat 167; its new span's misses go to round 26 (agent, from production log 67; for M5)

Production log 67. Decisions 71's plan, from beat 96, is in the rig up to chorus 2's held push. Beats 16–93 are round
24's to the bit.
- **Proposals 135–142 accepted:**
  - the horizon over the song, with the follows' build-time jitter on streams of their own;
  - the rig reading the plan from 96;
  - `main_restart_beat` per rotation;
  - her walk off the floor and back;
  - Lead 2's two whips drawn later, and Lead 1's pieces by beat;
  - the whip after a tuck turn, gated from 96;
  - the audit's release → walk from her stop;
  - the new spans in the pipeline.
  143 (the pieces tried) is recorded.
- **Question 89:** chorus 1's last 2.6 beats (93.3–96) lead into the plan's hold and push instead of round 24's whip
  and tuck turn. Taken: the patterns are unchanged and every check holds.
- **Question 90:** T5c's rule is for 72 only if the human re-plans chorus 1 (decisions 71, question 13).
- **Question 91:** taken. It changes no accepted reading.
- **Question 93:** the walk is taken as built: 1.1 m/s, 6.3 m at the farthest. The cameras' stage frames it.
- **Question 94:** the third dancer (S5.1) gets a body of his own and a path round her turn, in a round of its own with
  S5.1's camera.
- **Question 95:** the stand-in push at 168 stands until question 14 is answered.
- **Question 96:** the human sees the workbench video now, labelled. Eevee and the depth guides come with round 26.
- **Round 26, now** (questions 92 and 97). Beats 96–162's misses against round 24's levels, the main couple first:
  - the side pass at 162's cue a count early;
  - her dip in the whip at 107 back to the accepted whips' 2.4 cm;
  - the class's pelvis drops (tuck turn 5.8, side pass 6.6, underarm pass 5.7 cm);
  - the leads' legs through in side passes, back to round 24's count;
  - lane 5's whip at 159, its feet crossed into the hold;
  - Lead 1's hand jump at 142;
  - the two early sends.
  Beats 16–95 come out as round 25's. Timing gives way to geometry and safety (decisions 68).

## 76. 2026-11-29 — Chorus 1's count cards made true by the tape, not the dance; the held sugar push taken from chorus 2; F15's tag out (human, from human interventions 34; for M5 and the edit)

Human interventions 34.
- **Chorus 1 is danced as accepted** (the rig's bars 19–24, decisions 75). Decisions 71's re-plan
  (`alternatives.chorus1_held_push`) is not taken.
- **The edit makes its seven count cards true with a tape** (`config/m5_sequence.json` `tape`). The picture is a tape
  of the floor:
  - **S4.1:** play to count 2, then a VHS pause from beat 73.8 to S4.2's cut at 76, about 1.5 s. On "reel me in" an
    arrow draws on, showing Lead 2's pull drawing her in.
  - **S4.2:** play resumes on "Sugar" at count 3, slowed to 0.55×, so 4 lands on "push" (78.0).
  - **S4.3:** at speed, four beats behind the floor, so 5&6 land on "Five and six".
  - **S4.4's cut** rejoins the floor's own time. That is the sugar tuck at 84, as planned.
  - The validator maps each sung word through the tape: all seven cards are true, and nothing else moves.
- **The slowed S4.2 is the agent's addition** and goes to the human with the animatic.
  - The human asked for one pause. A single pause makes "Sugar on three" true, but the words are sung two beats
    apart while 3 and 4 are danced one beat apart, so without it "push on four" falls on her 5.
  - At normal speed, "push on four" shows her 5; S4.3's cut still makes "Five and six" true.
- **The arrow** is an overlay in the edit (decisions 6's cards), drawn as the lead's pull, from her toward him along
  the joined hands. The pause looks like a consumer tape: a frozen frame with tracking noise, and no brand marks or
  logos. Built at M7 with the other overlays, and seen at the animatic.
- **The held sugar push from chorus 2 on is taken** (decisions 71, question 14): chorus 2 at 168, the final chorus at
  312 and the outro at 348. It is the next rig round after round 26.
- **F15's tag is out.** The lyrics end without `[Whispered]` "I want half." Verasight's poll stays verified in the fact
  card but goes on no card.
- **The brief:** F15 is marked dropped in three places (the optional tag, the fact card, the checklist), and the Cut
  list's S4.1–S4.3 picture cells describe the tape.

## 77. 2026-11-29 — Route (b)'s second guard: screened keys; FLUX.2 draws women who lead as men; references per class dancer next (agent, from production log 69; for M5)

Production log 69; AI changes 24.
- **A woman who leads is drawn as a man.** S2.2's lead4 is drawn as a man at 30 of 40 keys (desc2, hair and hairw;
  seeds 86–93), and lane 4 becomes a man leading a woman on 3 of 20 seed runs. S6.3's desc2 takes lose her too.
  - Describing her doesn't fix it. Neither does darker hair, whether in the render or the words.
  - This breaks decisions 44 (the mixed roles must survive generation) the way decisions 72's whitening broke the
    skin, and the human hears it as such.
- **Screening keys is taken as a guard:**
  - each shot's first and last keys on several seeds;
  - each key judged by the check and the eye for every described dancer, the mixed-role couples' sex and roles, and
    the main couple's hold;
  - the best first key paired with the best last.
  It costs about 10–20 GPU minutes a shot, plus the eye on every key. It held S2.2's class dancers on seed 93's first
  key and 92's last.
- **No take passes yet** (the lead agent's review).
  - desc2 93→92 and hairw 93→92 hold the class dancers. Both redraw the instructor's and lead6's places with the same
    younger, differently-skinned people.
  - The draft's pass of desc2 93→92 is overturned. A key that holds the class must also hold the background
    characters: the instructor is a recurring character.
- **Question 4:** lead4's hair pass is dropped. She stays as cast, a grey bob.
- **Question 6:** the cameras' rule is taken as a second guard: a key mustn't see a dark-skinned or mixed-role dancer
  only from behind.
- **Next: a photographic reference per class dancer in view** (questions 5 and 7). It is the one model-side lever
  left that binds a person rather than a pixel, the way the Follow's two references hold her.
  1. One approved portrait per dancer (lead4, lead5, follow4, the instructor), made with FLUX.2 from their Blender
     render and described as cast. It must pass the check and the eye: skin, sex, age and hair as cast, no real
     person's likeness.
  2. S2.2's keys with those portraits as references, beside the Follow's, with short descriptions and screened on 4
     seeds.
  3. The best pair to LTX, judged by the check and the eye, the instructor and the mixed roles included.
  4. S6.3 the same, if S2.2 holds.
  On the GPU now, yielding to round 26's renders. No Blender build.
- **The portraits are working references, never on screen,** and are kept like the Follow's (decisions 35's s42).
  They are generated people, checked for no resemblance to real dancers, and are guardrail-bound.

## 78. 2026-11-29 — References in the keys don't hold the class; four East Asian dancers had been described as white; the screen with true descriptions next (agent, from production log 70; for M5)

Production log 70; AI changes 25.
- **A photographic reference per class dancer doesn't bind people to places.**
  - FLUX.2 swaps the references among the places. lead4 is a man at 9 of 12 keys, lead5's place holds someone else
    at 9 of 12, and the instructor is never drawn.
  - The references also move the main couple's Lead (age, and on one seed his skin).
  - The best mixed take recasts follow4 light-skinned for 0.3–1.3 s.
  - The lever is dropped for keys.
- **The portraits are kept** as the class dancers' working references, never on screen
  (`assets/gen/m5/skin/refs/`), like the Follow's s42. The human sees `review/m5_skin3_portraits.jpg` for likeness.
- **A correction to production logs 66 and 69 and decisions 74 and 77:**
  - desc and desc2 described follow5, follow6, lead6 and the instructor as white. Their figures wear MakeHuman's Asian
    skins. Every desc and desc2 key asked for white people at those places.
  - The descriptions are corrected (`config/m5_skin.json` `people`; v1 and v2 kept with the takes made from them).
  - From now on a description names what the figure is: its skin set, read from the figure's texture family, never
    the check's two classes.
  - Decisions 77's reversal of desc2 93→92 stands on consistency, but its "differently-skinned" is withdrawn: at those
    places the take changes the people and their age, and no skin change is shown.
  - The check's two classes can't see an East Asian dancer drawn white. The eye judges that, and the corrected
    descriptions ask for the right person.
- **Next: decisions 77's screen with the corrected descriptions, on S2.2 and S6.3.** It is the method route (b) would
  use in production, and it decides whether screening is enough.
  - First and last keys on 8 seeds per shot.
  - Each key judged by the eye: every described dancer's skin, sex and role, the instructor where she's in frame, and
    the main couple, the Lead's age included (question 5).
  - The best pair to LTX, judged by the check, the hand check and the eye.
  - Mid keys only where a recurring character enters mid-shot (question 4).
  Levers (a), the per-person pass from Blender's frame, and (b), Blender's class composited back, wait for its result.
- **The instructor** (question 3) is held where she is in frame and seen from the front. At S2.2's edge she is
  whatever LTX draws, as an unnamed dancer would be.

## 79. 2026-11-29 — Rig round 26 taken: the cue at 162, the dip at 107 and the class's pelvis drops fixed; round 27 builds the held sugar push (agent, from production log 71; for M5)

Production log 71.
- **Proposals 144–151 accepted:** the round's rules, all gated from beat 96, and the per-couple piece at lane 5's 159.
  Beats 16–95 are round 25's to the bit.
- **Questions 98, 99 and 101** are taken.
- **Question 100:** the side-pass legs and the hand jump at 142 wait for the cameras. The main couple's side pass at
  162 is fixed if a shot frames their legs.
- **Question 102:** no. The accepted span isn't touched (decisions 76).
- **Question 103:** Eevee with depth guides is re-rendered when the GPU is free, before the human sees the rig again.
- **Round 27: the held sugar push and chorus 2** (decisions 71, question 14; decisions 76). Beats 168–222, up to S8.1's
  clone unison at 223:
  - the held sugar push (SPH) as a new pattern: 1, 2, the reel on "reel me in", 3 on "Sugar", a held beat, 4 on
    "push", a beat's travel, 5&6. Every class couple dances it too, as the plan has it;
  - the hold at 178;
  - the extended pushes at 179 and 187 (the 2025 drift off the line);
  - Partner 3's whips at 195 and 203 with the whispers in their closed holds (S6.9, S7.2);
  - the pushes at 211 and 217.
  The same standing rules apply:
  - timing gives way to geometry and safety;
  - the cue a count early;
  - hands about 1 m/s and never over 1.3;
  - nothing worse than round 26 on any check;
  - beats 16–167 unchanged (diff against `renders/m3/dance_round26/`).
  - The reel is new geometry. He draws her in over two beats with no hip sway past her, and both bodies stay on
    their feet.

## 80. 2026-11-29 — Screening doesn't hold a woman who leads; one more model-side lever, then the choice to the human; no child-like figure at any key (agent, from production log 72; for M5)

Production log 72; AI changes 26.
- **With true descriptions, FLUX.2 holds lead4 at 1 of 32 keys** (S2.2 and S6.3, 8 seeds each, first and last). She
  is drawn as a man at 23 of them, and no pair of keys holds her. Screening holds dark skin most of the time, but not a
  woman who leads (decisions 44).
- **No child-like figure, ever** (the brief's guardrail). Two keys drew young-reading figures. From now on every key
  and every take is judged by eye for anyone who could read as a child, and any doubt fails the key or the take.
- **The descriptions are cut to the dancers whose face the ID pass sees, kept short** (question 2). They leak onto the
  main Lead: he is held at 6 of S2.2's 16 keys.
- **Next: lever (a), on the screen's own keys** (decisions 78), the last model-side lever before the human chooses:
  - a masked per-person pass on lead4 (and on the Lead where he's recast) at higher denoise (0.75–0.85), on a mask
    grown to where the key drew a person, with her portrait as the only reference and a description that names a
    woman and her clothes;
  - variants with and without the clause naming her partner (question 3);
  - the fixed keys to LTX, judged by the check, the hand check and the eye, and checked for children.
- **If lever (a) doesn't hold her, the human chooses** what route (b) gives up for the mixed-role couples:
  - Blender's class composited back over the generated frame: exact people, but a rendered look;
  - lead4's look changed to cues the model keeps as a woman: a change to the cast;
  - the mixed-role couples shown only in the camera-real Blender shots, kept out of route (b)'s mid shots;
  - or another generator.
- **Questions 4–6:** the Lead's own reference waits for route (b)'s stage. lead6 at S2.2's edge is unnamed. The eye
  screens for children.

## 81. 2026-11-29 — Lever (a) holds a woman who leads where she's big enough; small figures go to the human (question 19) (agent, from production log 73; for M5)

Production log 73; AI changes 27.
- **The per-person pass on a crop is taken for figures big enough:**
  - the dancer's region grown to the person the key drew there;
  - a crop around her upscaled to about 1 MP, at 0.75, with her portrait as the only reference and a prompt that
    names her alone;
  - pasted back through the feathered mask.
  It held lead4 at 5 of 6 passes in S2.2 (head radius about 45 px), and LTX kept her a woman leading through a take.
  The full-frame arm and 0.85 are dropped: 0.85 erases her. A pass must show a person drawn inside its mask.
- **Route (b) for a class shot is, from M5's route (b) stage:**
  1. short true descriptions of the dancers whose faces are seen;
  2. first and last keys screened over seeds;
  3. the crop pass on any mixed-role or dark-skinned dancer the best keys still get wrong;
  4. two or three LTX seeds screened;
  5. the skin check, the hand check and the eye on every dancer, children included.
  It costs about 30–60 GPU minutes a shot with the class in view, and the eye on every key and take.
- **LTX recolours a dancer both keys hold** (take 2's lead5: younger and lighter at 541–573, +2.06 stops). So the take's
  seed is screened too. If seeds don't fix it, the dancer's keys get a pass. The tone restore is never used on a
  recast.
- **Small figures, question 19 to the human.** Where a woman who leads, or a dark-skinned dancer, is small and dim in
  frame (S6.3's lead4, head radius 31 px), no lever holds her: 0 of 32 passes, erased at 18, a man at 11. The choices:
  - **(a) hold her close to the Blender render** in the keys, as decisions 74's hold40 did. She keeps who she is; at
    that size she looks a little rendered. **Recommended.**
  - **(b) the cameras keep mixed-role couples and dark-skinned dancers out of small, dim places** in route (b)'s shots:
    near enough to fix, or out of frame.
  - **(c) change her look** to cues the model keeps as a woman: a change to the cast.
  - **(d) accept what the model draws** for small background figures. The bias would then show on screen.
- **A short hand-check run** is judged by eye each time.

## 82. 2026-11-29 — Rig round 27 taken: the held sugar push danced on chorus 2's counts, Partner 3's whips with the whispers, Partner 4's exit; round 28 takes his hand at the whips, his follow's turn and the class's misses (agent, from production log 74; for M5)

Production log 74.
- **Proposals 152–160 accepted:**
  - the held sugar push (SPH), with a held tap's foot resting until a beat before its step;
  - the exit, a new item kind;
  - the horizon at 227, the spans chorus2 and verse3, and a follow's lag median not taken across a walk round;
  - a whip straight after a whip with a lead 15 cm or more taller, and 203's draw later;
  - his wrist's limits eased in with the closed hold, and his step of &3 in a side pass, both from 168;
  - the tooling.
  Every frame to 148.5 is round 26's to the bit.
- **Question 104:** taken. From 148.6 to 167 the dancers move by under 2 mm, most of it the Follow's leg swinging into the
  held push. From now on beats 16–167 are diffed against `renders/m3/dance_round27/` and must match it to the bit.
- **Question 105:** the send stays as it is, 0.15 beat ahead.
  - In the compression her hands are on his, so she feels the push as it starts.
  - A sooner cue shortens the held beat, which is the point of the move.
  - The human sees it in the review video.
- **Question 106:** round 28, because S6.9 is a close shot of the whip at 195's hold.
- **Question 107:** taken. The 0.9 cm more dip at 203 clears 15 cm of crossed feet (decisions 68).
- **Question 108:** round 28, before the clones.
- **Question 109:** the table, the door and his walk stay the rig's guesses until S7.3's camera is set.
- **A correction to decisions 79:** only the main couple dances the held push at 168. The class's come at 312 and 348,
  as the plan has it, and the round followed the plan.
- **The whispers** at 195 and 203 put his nose 48–50 cm from her ear, as S2.5's accepted 47. Whether S6.9 and S7.2's
  "lips at her ear" need his head to lean is for the animatic.
- **Round 28: the misses in beats 168–222,** gated from 168:
  - his hand on her back as the whips' holds form (Partner 3's at 195, lane 0's at 189): no hand jump over 3 cm, his
    fingers no deeper in her back than round 26's 1.6 cm;
  - Partner 4's follow (follow2) watches him leave with her body, not her head alone. Today her head is turned 57–70°
    on her shoulders for ten beats. She turns her feet and body after him, with her head no more than about 45° off
    her shoulders;
  - the class's misses:
    - the tuck after a tuck at 177 (her legs through, 4.8 cm);
    - the side pass's anchor at 217 (7.5 cm down);
    - follow0's free hand at 191 (1.42 m/s);
    - the tuck turns' closeness (12 fails, noses 22.9 cm);
    - the small rows.
  The standing rules apply:
  - beats 16–167 identical to round 27;
  - nothing worse than round 27 on any check;
  - timing gives way to geometry and safety;
  - a general rule over a per-couple piece where one exists;
  - Eevee with depth guides for the final run when the GPU is free.
- **Also, in parallel: S2.2's take seeds screened** (decisions 81's step 4) on take 2's keys, the take where lead4 held,
  to find a take that passes for lead5 too.

## 83. 2026-11-29 — S2.2's take seeds don't find a take that holds every dancer; lead5 is a small figure too, so S2.2 waits on question 19; the key screen judges each dancer's whole look (agent, from production log 75; for M5)

Production log 75; AI changes 28.
- **Decisions 81's step 4 doesn't rescue S2.2.** Five takes on seeds 115–117 hold lead4 and fail on someone else:
  - lead5 is drawn young and lighter as his face turns into the light;
  - or follow5 is recast as a double of follow4.
  lead5's pass with his portrait draws someone else at both keys. No take from this step is used.
- **lead5 is a small figure** (head radius 32 px at the first key), the size at which S6.3's lead4 (31 px) failed. S2.2
  goes with question 19, and the human hears the new evidence with it. Production log 66's hold40 take, made close to
  the render, held all four dark-skinned dancers, lead5 among them.
- **From now on, the route (b) class pipeline (decisions 81) adds:**
  - every dancer seen at a key is described in that key's prompt (question 9);
  - the two keys must agree on each described dancer's look (age, hair, glasses, clothes), not only skin, sex and
    role, at the key screen and in the take (question 11);
  - the check at the key comes before any take, and a pass whose dancer reads drawn light at its key is refused
    (question 10);
  - no per-dancer pass on a dancer Blender sees from behind at that key (question 12);
  - a shade drift in clothes is fine, but a change of garment within a take fails (question 13);
  - no cap on take seeds yet. Seeds aren't screened further on a pair whose keys disagree (question 7).
- **Question 8:** Blender's face there is dark (L* about 8). The lightening is LTX's, as he turns into the light.
- **No more GPU on route (b)'s class shots until question 19 is answered.**

## 84. 2026-11-29 — The camera plan taken as the animatic's working plan; question 19's reach is 22 route (b) shots; a second pass after round 28 and the crowd (agent, from production log 76; for M5)

Production log 76.
- **Proposals 1, 2 and 4 are taken:**
  - `config/m5_cameras.json` and `scripts/m5/camera_plan.py` are M5 stage 2's working plan;
  - the lane lock keeps crew space;
  - closes follow her face round where the dance turns the couple.
  The paper shots stay on stand-ins until the rig covers them.
- **Question 19's reach, for the human** (proposal 3, with my correction). The packed 2015 wides stay camera-real
  Blender (decisions 68), so their dancers render as cast. That leaves 22 route (b) shots with a dark-skinned or
  mixed-role dancer under 40 px at a key:
  - 5 thin wides (S6.1, S6.2b, S6.6, S6.7, S7.1), where every dancer is small;
  - 17 mediums, closes and inserts. Cameras can clear 9 of them, mostly by taking the dancers out of frame.
  The recommendation is unchanged: (a).
- **C1:** overheads go with the small figures. Every dancer in them is small and seen from above, so question 19's
  answer covers them.
- **C2:** the 2015 wides are camera-real (decisions 68). The 2025–2026 wides go with question 19.
- **C3:** the 9 variants wait for question 19. Under (a) the planned cameras stay. Under (b) the variants are taken.
- **C4:** the cleared couple is accepted for the animatic. The second pass makes rule 2 (a dark-skinned dancer in
  view) a hard constraint: where clearing a couple loses it, the camera moves (raised, or from the slot's end) or the
  shot keeps the couple and steps back.
- **C5:** the seven shots step back, with the lens scaled to keep the framing. 2 m is a hard limit.
- **C6:** S4.5 is taken as built: from behind her shoulder, the sign deep in frame, her head turning from profile.
- **C7:** S6.7 is taken. A small red light is enough for a motif that only hints.
- **C8:** S2.2, S6.9 and S7.4's motifs must be in frame:
  - the camcorder (S2.2);
  - the tapes through the door (S6.9);
  - the hall window's frame (S7.4).
  The second pass searches with them as required landmarks.
- **C9:** the cut rule is reported at M5. The animatic shows the cuts as cued, and the human judges them at the gate.
- **C10:** the banner stays where it hangs. It's a set piece, and the room doesn't move for the dance.
- **C11:** shots with no dancers in frame (S2.6, the door scene's inserts, S7.4) are exempt from decisions 67.
- **C12:** the accepted span isn't touched (decisions 76). The animatic moves S3.1/S3.2's cut to just before 58.4, so
  S3.2 shows him taking her hand. The human sees it at the gate.
- **C13:** S2.5 gets a static camera on the DJ line. Seven cleared dancers is too many, and her face turning through
  the whip is natural.
- **C14:** cast with the door scene: the service roles (DJ, doorman, bar) aren't all dark-skinned, and none of them is
  the only dark-skinned person in their shots (decisions 69's trope).
- **C15:** a seed stream `m5_cameras` is added when the first drift move is built.
- **Rule 3 (decisions 77) applies to background dancers.** A principal seen from behind at a key, like Partner 3 in S6.9
  and S7.2's whispers, is judged by the check at the key.
- **The second pass**, after rig round 28 and the solved crowd:
  - on the new joints, with the crowd's occlusion and dancers;
  - rule 2 and crew space as hard constraints;
  - the required motifs;
  - C5, C12 and C13;
  - question 19's answer.

## 85. 2026-11-29 — Rig round 28 taken: his hand off her back as the holds form, Partner 4's follow turns after him, 177 and 217 fixed; the tuck turns' closeness line set at the accepted 22 cm; round 29 solves the crowd by year (agent, from production log 77; for M5)

Production log 77.
- **Proposals 161–167 are accepted,** every rule gated from 168:
  - his palm kept off her back while a hold forms;
  - a contact breakdown per dancer;
  - a follow left by her lead's exit turns her body after him;
  - her tuck compression 3 cm further from him;
  - a pass's &5 or kick lifting early on a long stride;
  - the tooling.
  Beats 16–167 are round 27's to the bit.
- **Question 110:** taken (2 frames at 1.4 cm, within round 26's accepted 4 at 1.7).
- **Question 111:** the compression stays, because it clears legs through legs (decisions 68). The forces' 13.4 is about
  round 24's accepted 13.2.
  - The closeness line for tuck turns is the accepted spans' 22.0 cm. 25 cm stays the audit's flag.
  - The new spans' closest is 23.3.
- **Question 112:** a follow's held hand is left out of the free-hand measure. Held hands have their own row.
- **Question 113:** no round of its own. The small rows near round 24's levels go on a list for one polishing round
  over the whole song before M7, after the human sees them at the animatic.
- **Round 29: the crowd by year, solved with floorcraft, beats 16–223** (decisions 43, 44, 46; config/m5_sequence.json
  "floor"). Each couple's motion is the rig's own solve, not a copy:
  - **The slots:** part A2's accepted layout (`renders/m4/crowd/take_f/layout.json`: 57 social couples, their figures
    and fits, roles mixed, 9 of 57 not a man leading a woman).
  - **Their dance:** each couple solved as a class lane is: its own patterns from `class_patterns`, phrase-aware, a
    drawn level and start offset, and a seed stream of its own in `config/seeds.json`. S4.7a's sugar-push run is
    copied into the crowd at offsets inside the run, as the plan has it.
  - **The density by year:**
    - 64 couples from the song's start;
    - thinning in S5, off screen between S5.1 and S5.8, the east column's lanes emptied first;
    - in 2025, the class and three social couples (W06a, E07a, W09a), with at least one woman leading a man among them;
    - in 2026, the class alone from 200.
  - **Floorcraft through 223:**
    - rotation 1's walk round past the east column's inner slots (short anchors, or parting as she passes);
    - S5's path off the floor kept clear;
    - rotation 2's walk round past E07a (moved, or walked round);
    - S7.3's path to the table and the door.
  - **Checks:**
    - nothing through anything, crowd against crowd and against the class;
    - near misses of 5–20 cm are wanted;
    - the class's standing checks on every crowd couple, in their own table.
  - **The class and the main couple stay round 28's to the bit** (16–222, `renders/m3/dance_round28/`). The crowd yields
    to them.
  - **Output:** the crowd's joints per span in `renders/m5/crowd_solved/<span>/joints.npz` (kp_<name> on the class's
    frames) and `renders/m5/crowd_solved/people.json` (name → role, skin, woman, partner, slot). The camera plan reads
    these unchanged (decisions 84).
  - Eevee previews with the crowd where the GPU allows, and a review video of the 2015 floor, the thinning and rotation
    2's walk round.
- **Then:** the camera plan's second pass on the solved crowd (decisions 84), then round 30, the clones from 223 and the
  freeze.

## 86. 2026-11-29 — Rig round 29 taken: the crowd danced by the rig, by year; 35 couples at S5.1; the crowd recast younger and dressed before the animatic; round 30 the clones and the freeze; the camera plan's second pass (agent, from production log 78; for M5)

Production log 78.
- **Proposals 168–174 and 176 accepted.** The crowd is danced by the rig's own solve on part A2's slots, by year. It
  parts for rotation 1's walk round, nothing goes through anything, and the class is round 28's to the bit.
- **Question 114:** W05a stays, a woman leading a man on the 2025 floor (decisions 44).
- **Question 115:** the plan's density table is followed: 35 couples at S5.1.
  - The cut at 120 is the year's jump to 2019, so 29 couples are gone across it, spread so the floor reads thinner
    without a hole.
  - Decisions 85's "off screen between S5.1 and S5.8" was my misreading of the plan.
- **Question 116:** no passes on the packed floor, taken as floorcraft for the animatic. The human sees it there.
- **Questions 117 and proposal 175: the crowd is recast and dressed before the animatic.**
  - Today's crowd skews old: 58 "old" figures, 51 middle-aged, 5 young, and every dark-skinned dancer is old or
    middle-aged.
  - The recast keeps each slot's role, sex and body size, so the solved motion fits. It mixes ages from the twenties to
    the sixties, every one plainly an adult, and keeps about half dark-skinned.
  - New MPFB people are built where the library has none (young dark-skinned adults, decisions 69's finding).
  - A2's dressing is retargeted onto the solved motion.
- **Question 118:** the crowd's standing-check misses are left for the animatic. A crowd dancer a medium or close sees
  is polished then, from the camera plan's second pass.
- **Round 30: the clones and the freeze, beats 223–288** (config/m5_sequence.json main and lanes, floor.clones,
  rig_new rank 12):
  - question 115's 35 couples at S5.1;
  - from S8.1 (223), the floor full again: 64 couples, every dancer but the Follow a clone, on two builds (one per
    role, from white donors; lane 4's woman lead wears the lead clone; the instructor too);
  - every couple in unison with the main couple (offsets 0) through the plan's items: SP ×3, TUCK, a hold, XSP ×2,
    SP;
  - the slots turned 180° are checked against their neighbours for bodies through bodies;
  - the freeze at 266.5, in SP 264's tap, held to 288: every joint held, a balanced pose a real dancer could hold
    (her tapped toe down, his weight on both feet), nobody mid-step;
  - the class's 16–222 and the crowd's 16–223 unchanged, except question 115;
  - output as the crowd's, for the camera plan.
- **In parallel:**
  - the camera plan's second pass on the solved crowd (decisions 84);
  - the crowd's recast and dressing (above).

## 87. 2026-11-29 — Rig round 30 taken: 35 couples at S5.1, the clone floor in unison from S8.1, the freeze to 288 (agent, from production log 79; for M5)

Production log 79.
- **Proposals 177–184 accepted:**
  - the thinning at 120;
  - atomic writes;
  - the clone floor's solve on two builds (M4's donors), placed on 63 slots by rigid moves;
  - the freeze;
  - the outputs, checks and tooling.
  The class's 16–222 is round 28's to the bit, and the crowd's 16–223 is round 29's except S5.1's thinning.
- **Question 119:** her compression lean stays in the freeze. The two bodies push into each other like an A-frame and
  hold while both push. It reads as the plan's "mid-push", and the freeze stays on the music's stop.
- **Question 120:** yes, his weight on both feet as built.
- **Question 121:** E12a's 8 cm move stays, on the clone floor only.
- **Question 122:** the clone floor is exempt from "not copied". Identical motion is the image (decisions 43, 68).
- **Question 123:** the camera plan adds the clones and freeze spans. Clones are exempt from rules 2 and 3 and from
  question 19.
- **Question 124:** the instructor stands in the lead clone's build.
- **Question 125:** the clones stay on figs 24 and 27 (every bone within 4–5% of the builds). The donors' own
  skeletons only if a close shot at M7 shows the difference.
- **The rig now covers beats 16–288.** Left:
  - the final chorus and outro, solve D (304–378, with the six montage variants D_k and the second freeze);
  - the door scene (124–143) and S1.3's coat;
  - the third dancer (S5.1);
  - Partner 4's box;
  - the reel to her ear at 348 (rig_new rank 1).

## 88. 2026-11-29 — The camera plan's second pass taken for the animatic; S6.9's tapes become a one-beat insert; question 19 recounted with the crowd (agent, from production log 80; for M5)

Production log 80.
- **Proposals 1, 2 and 4 accepted:**
  - the second pass is the animatic's cameras (56 shots computed, 20 repaired);
  - clearing crowd dancers from the crew's 2 m is the last repair, reported per shot;
  - S6.9's tapes become **S6.9a**, a one-beat insert from the camcorder's corner, cut from S6.9's own span. The cut
    list gains the row with the animatic's other edit changes.
- **C16 (S4.7, S4.7b):** a static close on a long lens from outside the crowd, as S2.5 took (decisions 84, C13). The
  cut list keeps "his face out of frame", and 2 m stays hard.
- **C18:** the cleared crowd dancers are accepted for the animatic.
- **C19:** for crowd dancers, rule 3 is reported, not a camera constraint. The check at the key (decisions 83) and
  question 19's answer hold them. For the class it stays a constraint (decisions 84).
- **C20:** S4.2 keeps a profile close on the connection, as the cut list asks, clearing lane 1's couple or a crowd
  couple for the crew. The slot-end repair is rejected.
- **C21:** S1.4's picture is the camcorder, so the Follow's check doesn't apply. S3.2b's camera moves or rises until
  she is at least partly in view.
- **C22:** S2.2 at 31 mm, with the camcorder in the background, is taken.
- **C23:** in S9.2, S9.5 and S9.7 the clones are the picture. Any clone couple meets the push and "hands joined".
- **C24:** S8.3a's watchers are staged as still clone figures at the rail for the animatic.
- **Question 19, recounted** (proposal 5): 24 route (b) shots have a dark-skinned or mixed-role dancer under 40 px at a
  key. That's 189 dancer-shots, 124 of them the crowd's at 8–38 px. Cameras can't keep a packed crowd's small dancers
  out of frame, so option (b) reaches fewer shots than before. The recommendation (a) stands.
- **Next for the cameras, with the animatic's build:**
  - C16, C20 and C21's repairs;
  - S6.9a;
  - S10–S12 once round 31 lands.

## 89. 2026-11-29 — The crowd's recast and dressing taken; figs 8, 23 and 43 out of every crowd; casting read from the cast file (agent, from production log 81; for M5)

Production log 81.
- **P1, P2 and P6 accepted:**
  - `config/m5_crowd_cast.json` is the crowd's working cast: 114 dancers on 38 figures, 20 of them new (figs 54–73).
    Young, middle-aged and old are 39/39/36, each band about half dark-skinned, with the mixed-role dancers spread over
    looks.
  - The dressing runs on the rig's solve, re-run per shot window.
  - `blender/m5_crowd_people.py` stays the way to add crowd people.
- **P3 and K2:** figure, skin and age per crowd dancer are read from `config/m5_crowd_cast.json` by every reader: the
  camera plan's rule 2 and question 19, the skin check and route (b)'s prompts. `people.json` stays the rig's solve
  record, and the camera plan re-runs on the cast.
- **P4 and K4:** figs 8, 23 and 43 failed the eye check for anyone who could read as a child (decisions 80). They leave
  every crowd and the perimeter's pool (`config/m4_look.json` crowd.perimeter.figs) from now on. The M4 takes that drew
  them are archived research, not on screen.
- **P5 and K3:** the rig exports and checks the crowd from its first counts, for S1.1–S1.3.
- **K1:** one more try at a young East Asian man and woman, built at 35 with the middle-aged texture, kept only if they
  read plainly adult. Today the young third has East Asian ancestry only in two mixed looks.
- **K5:** the look-alike pairs stay, each at least 6 m from its double.
- **K6:** the 2025 four are taken as cast.
- **K7:** the builds are accepted. New solve bodies only if the animatic shows a sameness.
- **K8:** the outfit cycle is narrowed to denim, black, grey and khaki for the camera-real wides.
- **The superseded first-round lineup and faces renders were overwritten, not archived.** It's noted in production log
  81, and the rule stands: superseded renders go to `archive/`.

## 90. 2026-11-29 — Rig round 31 taken: the final chorus and outro, the reel to her ear, the final freeze and the montage variants; round 32 finishes the rig for the animatic (agent, from production log 82; for M5)

Production log 82.
- **Proposals 185–192 accepted:**
  - solve D from the start pose at 304, the clone floor in unison;
  - the reel to her ear at 348: his upper body leaned before the arms are solved, his face 16 cm from her right ear,
    noses at least 25.7 cm apart;
  - the final freeze in the anchor;
  - the six montage variants;
  - the bridge span holding the frozen frame;
  - the outputs, checks and review renders.
  Everything before 288 is unchanged.
- **Question 126:** her turning her face away to listen stays.
- **Question 127:** her hands' jumps of up to 8 cm at the montage cuts are accepted.
- **Question 128:** the bridge span stays.
- **Question 129:** the lead clone's face is the dressing's.
- **Question 130:** the fused hands are staged on the freeze's joined hands, nothing more from the rig.
- **The rig covers beats 16–378.** Round 32 finishes it for the animatic:
  - **the crowd's first counts** (decisions 89, K3): exported and checked from the crowd's first counts for S1.1–S1.3,
    the class at its start pose;
  - **the third dancer** (S5.1, rig_new rank 6): a shadow track at her shoulder, walking with her into the compression
    and off the floor. Nothing through anyone; her right arm and Lead 2's left are the known risk (decisions 20);
  - **the door scene's blocking** (S5.2–S5.7, S1.3's coat; rank 2's fallback): the rig gives her walk and stance on
    their own clock. The closes (the coat, the handle, the phone, the stranger at her ear) are stills or stagings at the
    animatic;
  - **Partner 4's box** (S7.3, rank 5): the lift from the table, the two-handed carry, the step up onto the perimeter.
    The hands stay in the rigid box, the feet on the step;
  - beats 16–378 unchanged, except what these add.
- **Then the Blender animatic at 540p** (decisions 68's stage 3), with the camera plan's third pass and the dressed crowd.

## 91. 2026-11-29 — The crowd recast's follow-up taken: two young East Asian adults, plainer trousers, the banned figures out of every pool (agent, from production log 83; for M5)

Production log 83.
- **K1 done:** figs 74 and 75, an East Asian man and woman built at 35 on the middle-aged texture, read plainly adult.
  - Three young light-skinned dancers of their sex move onto them.
  - Every count is kept: young, middle-aged and old 39/39/36, 57 dark-skinned.
  - East Asian dancers go from 15 to 18, three of them young.
- **K8 done:** the crowd's trousers take their own cycle (denim, black, khaki, grey, dark denim), and skirts and suits
  greys only.
- **P4 done:** figs 8, 23 and 43 are out of the perimeter's pool, A2's casting and the M5 crowd's.
- **K9:** figs 74 and 75 go into `config/m5_figure_skins.json` with the band as cast.
- **K10:** charcoal stays.
- **K11:** A2's perimeter people join the 2015 wides at the animatic, with the new trouser colours.
- **K12:** fig 2, the silhouette in the window across the street (S7.4), leaves the perimeter's pool.

## 92. 2026-11-29 — The camera plan's third pass taken but for the whisper closes S4.7 and S4.7b (agent, from production log 84; for M5)

Production log 84.
- **Taken:**
  - the crowd's figure, skin, age and sex read from `config/m5_crowd_cast.json`;
  - S4.2 a profile close on the joined hands;
  - S3.2b raised until the Follow is found;
  - S6.9a, a one-beat insert from the camcorder's corner, the tapes through the door ajar (S6.9 now 197–199, S6.9a
    199–200, as edit-time cuts);
  - the banned figures checked in every shot (none appears).
  Every hard constraint holds in the 57 computed shots.
- **Question 19 recounted with the cast's skin:** 26 route (b) shots, 174 dancer-shots (66 class, 108 crowd) across 52
  dancers. The human hears the number with the question.
- **C25: S4.7 and S4.7b's static closes on 169 mm aren't taken.** At their middle frames they show the back of her head
  behind crowd heads. One more try, in order:
  1. a raised close (2.3–2.6 m) on a long lens, over the crowd's heads, at the angle where his mouth overlaps her ear in
     frame and her face reads;
  2. failing that, the crew space for these two closes only down to 1.5 m, with the nearest crowd couple cleared.
- **C26:** no crew circles in the crowd's solve. Each shot clears its own few dancers.
- **C27:** S10–S12 follow round 32.

## 93. 2026-11-29 — The whispers lean in: round 33 gives S4.7, S4.7b, S6.9 and S7.2 the reel's lean; S2.5's goes to the human (agent, from production log 85; for M5)

Production log 85.
- **No camera makes the rig's whispers read as lips at her ear.** His nose stays 42–46 cm from her ear, and the
  whip's closed turn carries them round through the words.
- **C28 taken: round 33**, after round 32, gives the whisper beats the lean round 31 built for S11.8: his upper body leaned
  before the arms are solved, his face about 15 cm from her ear, noses at least 25 cm apart, nothing over 1.3 m/s, his
  lean readable a count early. That covers:
  - S4.7, "Cancel anytime", the whip at 99, about 101–103;
  - S4.7b, the whip at 107, about 110–112;
  - S6.9, the whip at 195;
  - S7.2, "one listening in", the whip at 203.
  Everything else in those spans is unchanged, and the camera plan's `--whisper` search re-runs on the new joints.
- **S2.5's whisper** (the whip at 40, 47 cm) is in the human's accepted span (decisions 76). Whether it gets the same
  lean, posing only with the dance unchanged, is asked at the animatic.
- **C29:** S4.7's 262 mm raised camera stands in for the animatic until then. S4.7b keeps its placeholder.
- **C30:** S6.9 needs only lips at her ear, so the lean covers it.

## 94. 2026-11-29 — The lead does all the leaning; question 19 taken as (a); the working photos pass; F11 accepted on a condition being clarified (human, from human interventions 35; for M5)

- **Round 33's whispers** (decisions 93): only the lead's upper body leans (chest, upper chest, neck, head).
  - The follow's joints, head included, stay identical to the solve without the lean.
  - The joined hands and the connection's forces are unchanged, so she dances what she danced.
  - The standing modes still hold: his face at her ear, noses at least 25 cm apart, nothing through anything, his
    head under 1.3 m/s and readable a count early. With her head no longer turned away, he finds her ear from beside
    it.
  - **Round 31's reel at 348 is redone the same way:** her 50° head turn comes out (it reverses decisions 90's answer
    to question 126).
- **Question 19: (a), hold close to the Blender render.** In route (b)'s keys, a dark-skinned or mixed-role dancer under
  40 px at a key (the camera plan's question 19 rows: 26 shots, 174 dancer-shots) is held near the render, as
  production log 66's hold40 held them.
  - Every other step of decisions 81 and 83's class pipeline stays.
  - Route (b)'s stage for the class's shots is unblocked once the animatic is approved.
- **The working photos pass the likeness check.** They stay working references, never on screen (decisions 78).
- **F11** is accepted by the human on a condition: "as long as it takes into account the hold for the instructions in
  the chorus". The condition's reading is asked back before the brief's F11 status changes.

## 95. 2026-11-29 — Rig round 32 taken: the rig finished for the animatic; round 33 leans the whispers (the lead alone) and cleans the door scene and the box (agent, from production log 87; for M5)

Production log 87.
- **Proposals 193–201 accepted:**
  - the prelude span with the crowd's first counts;
  - the third dancer at her shoulder (0.40 m behind, 0.40 m out);
  - the door scene's blocking on its own clock (`renders/m3/dance/door/`, `door_s13/`, `door.json`'s props, moments and
    palms);
  - Partner 4's box, with its path out through `out_via` and `box.json`;
  - the perimeter step;
  - the tooling.
  Everything else is unchanged: the class before 288 but verse 3's exit, and the crowd but the third dancer.
- **Question 131:** the crowd holds still through S1.1.
- **Question 132:** the third dancer leaves the floor at the cut at 124 and walks with her through the door scene.
- **Question 134:** the camera plan re-aims S5.6 on the rig's marks.
- **Question 135:** the wider offset is accepted.
- **Round 33:**
  1. **The whispers lean, the lead alone** (decisions 93, 94): S4.7 (the whip at 99), S4.7b (107), S6.9 (195) and S7.2
     (203), and the reel at 348 redone without her head turn.
     - The follow's joints, head included, and the joined hands stay identical to the solve without the lean, diffed.
     - His face is about 15 cm from her ear, from beside her head, with the noses at least 25 cm apart, nothing through
       anything, and his head under 1.3 m/s, readable a count early.
  2. **The box (question 133):** an open hand on the box's faces, with no fingertip inside it.
  3. **The door scene:**
     - the stranger's shin out of hers (4 frames, 1.4 cm);
     - her reach to the hook at most 1.3 m/s against her body.
  Everything else is unchanged, diffed against `renders/m3/dance_round28/`–`round32/` and the crowd's files.

## 96. 2026-11-29 — The animatic's first slice taken; chorus 1's tape resumes at her tap; slice 3 (the clones) next while round 33 runs (agent, from production log 88; for M5)

Production log 88.
- **Slice 1 is taken:** S1.1–S4.7c, 27 shots at 960×540, cut to the draft with the overlays. The pipeline
  (`blender/m5_animatic.py`, `scripts/m5/animatic.py`, `config/m5_animatic.json`, the Remotion animatic composition)
  is the animatic's.
- **The tape's S4.2 resumes from rig beat 74.0, her tap, at 0.5×** (it was 73.8 at 0.55×):
  - her 3 shows at the cut, on the count's beat, against "Sugar" sung at 75.79;
  - her 4 lands on "push" (78.0, the word 78.01);
  - S4.2 meets S4.3 at rig 76 with no skip.
  The plan's S4.1 pause is unchanged (rig 73.8 from 73.8 to the cut at 76). The 0.2 beat skipped at that cut can't be
  seen.
- **A1:** the camera stays frozen in the pause. **A2:** the glyph stays. **A3:** the arrow is the lead's pull, for the
  human to judge. **A5:** the perimeter keeps the library's colours. **A6:** the burn-in stays on the review copies.
- **A7:** S2.5's whisper goes to the human with this slice: the same lead-only lean as round 33's, or as accepted.
- **A8:** S2.6's camera frames the apartment window across the street, dark and empty in 2015.
- **A9:** S2.3 (her face at the key), S3.1 (the Follow in view a third of the shot), S4.7 and S4.7b go back to the camera
  plan after round 33, then are re-rendered.
- **Next for the animatic,** pinned to the committed rig (37a54e3):
  - S4.2 re-rendered with the new tape;
  - slice 3, S8.1–S9.9, the clone floor and the freeze, which round 33 doesn't touch: the clone builds dressed (figs
    36 and 25 as decisions 68's donors), S8.3a's rail watchers as still clones (decisions 88, C24), the year 2026.
  Slice 2 (S5–S7) and slice 4 (S10–S12) wait for round 33 and the camera plan's next pass.

## 97. 2026-11-29 — The animatic's slice 3 taken; the status page on the laptop, the hall's people cloned, the watchers looking down; the window across the street checked lit (agent, from production log 89; for M5)

Production log 89.
- **Slice 3 is taken:** S8.1–S9.9 on the clone floor and the freeze, cut to the draft. S4.2's re-render is taken too.
- **A10:** the slot line drawn on the class line is accepted for the animatic.
- **A11:** S9.6's status page goes on the DJ laptop's screen, lighting the booth green, not over the whole frame.
- **A12:** S9.8's fused hands read faintly, in a sliver of light. S9.9 stays dark until her phone.
- **A13:** from S8.1 the hall's own people are clones too.
- **A14:** the watchers keep the one face and tilt their heads to look down at the floor.
- **A15:** each shot's frames take that shot's tape segment, so S4.2's first frame plays.
- **The window across the street** (a guardrail: lit to the end) is checked in every slice. Wherever the apartment
  window is in frame from S7.4 on, it is lit.

## 98. 2026-11-29 — The arrow taken with its head over its line; the pause symbol more prominent; S2.5 stays as accepted (human, from human interventions 37; for M5)

- **S4.1's arrow** is the human's reading too. Its head is drawn over its line, so the shaft ends under the head and
  nothing of it shows through.
- **The pause symbol** is kept and made more prominent: larger, brighter, with a dark backing so it reads on the
  paused frame at a glance. The VHS noise stays.
- **S2.5's whisper gets no lean** (decisions 93's question to the human, answered). The accepted span is untouched.
  Round 33's leans are S4.7, S4.7b, S6.9, S7.2 and the reel at 348.

## 99. 2026-11-29 — The animatic's fixes taken; the watchers lean on the rail; the window guardrail judged on each shot's record (agent, from production log 90; for M5)

Production log 90.
- **Taken:**
  - S4.2's first frame plays on the tape, so "SUGAR on 3" shows 3.0 as it comes on;
  - S9.6's status page on the laptop;
  - S9.8's hands in a sliver of light;
  - the hall's people cloned from S8.1;
  - the watchers looking down;
  - the arrow's head over its line, and the pause symbol 2.5× larger on a dark backing (decisions 98);
  - the window check in every render.
- **A16:** the watchers lean on the rail, hands on it, at slice 3's next pass.
- **A17:** the window guardrail judges each shot's own record, with the dancers. Any sighting from S7.4 on must be lit.
  Both counts stay in the report.

## 100. 2026-11-29 — The REC dot stays in the corner; a tracking frame follows her (human, from human interventions 38; for M5)

- **S2.2's overlay:** "● REC" fixed in the frame's corner, the camcorder's own indicator, never beside a person. A
  camcorder-style tracking frame (thin white corner brackets) follows the Follow from the shot's real camera, so she
  reads as the one being recorded.
- **The same rule everywhere:** a REC indicator never moves with or sits beside a person.
- **The cut list's S2.2 overlay cell** is laid as a suggestion in the brief: "REC dot fixed in the corner (the
  camcorder's); a tracking frame follows her". `docs/cut_list.md` is mirrored once it's accepted.

## 101. 2026-11-29 — The slot line is drawn on the floor, behind the dancers, along the main couple's own slot (human, from human interventions 39; for M5)

- **The slot line is part of the scene, not a flat overlay:** a glowing strip on the floor plane (emissive, with a soft
  glow onto the boards), so dancers' bodies and feet occlude it.
  - It runs the main couple's actual slot, end to end, as the rig places it at that beat. This replaces A10's drawing
    on the class line.
  - In S1.2 it glows on as the floor starts.
  - In S8.2 it stays crisp while the floor warps around it.
  - In the overheads (S4.4, S11.4) it is the line the picture names.
- **The Cut list's S2.2 cell is accepted** (Cut list tab rev 9, mirrored).

## 102. 2026-11-29 — Rig round 33 taken: the whispers lean with the lead alone; round 34 tries a half step for the reel at 348 (agent, from production log 91; for M5)

Production log 91.
- **Proposals 202–208 accepted:**
  - the whisper lean (`dance.whisper_lean`, `config/whispers_rig.json`), run after the dance's own frame, the follow
    untouched;
  - the box's open hands;
  - the door scene's third dancer eased back, and her reach.
  Every follow is unchanged to the bit but for her head turn at 348, which came out (decisions 94), and her eased reach
  in the door scene.
- **Question 136:** round 34 tries his half step in toward her right side in the reel's held compression, his feet
  only.
  - Her joints and the joined hands must stay unchanged, the noses at least 25 cm apart, and nothing through anything.
  - Taken if his face reaches about 20 cm from her ear. Otherwise round 33's 34 cm stands.
  - Not (b), the noses at 16–17 cm, nor (c), her head turning, which reverses the human's ask.
- **Question 137:** his joined hand turns a few degrees about the palm, the palm's contact unchanged, to ease his wrist.
- **Question 138:** accepted.
- **Question 139:** accepted for the animatic. Palms within 2 cm of the box goes on the polishing list.
- **Question 140:** the hook's hold ends 0.1 beat earlier.
- **The camera plan's next pass runs now**, beside round 34 (decisions 92–101):
  - S4.7, S4.7b, S6.9 and S7.2's whispers re-searched on the leaned joints (`--whisper`);
  - S2.3 (her face at the key), S3.1 (the Follow in view), S2.6 (the apartment window across the street);
  - S5.6 re-aimed on the rig's marks, S7.3 on Partner 4's new path;
  - S8.2 tilted to take in her slot (decisions 101);
  - S4.2 on the new tape;
  - the prelude and the door scene's shots;
  - S10–S12 on solve D. S11.8 is re-run after round 34.

## 103. 2026-11-29 — The REC, slot-line and rail fixes taken; the animatic re-checks every camera when the camera pass lands (agent, from production log 92; for M5)

Production log 92.
- **Taken:**
  - REC in the corner with a tracking frame on her (decisions 100);
  - the slot line as a glowing strip on the floor along the main couple's own slot (decisions 101; S1.2, S4.4 and
    S8.2 now, S6.6 and S11.4 in their slices);
  - the watchers' front row leaning on the rail.
- **A18:** the back row stays standing behind them.
- **A19:** S8.2 and S4.2 were rendered on camera files from the camera plan's pass, which is still running. When it
  lands, every shot's camera is checked against the committed plan, and any that differs is re-rendered.

## 104. 2026-11-29 — Rig round 34: the whispers' hand and the hook taken; the reel at 348 goes to the human (question 20) (agent, from production log 93; for M5)

Production log 93.
- **Taken:**
  - the whispers' joined hand turned about the palm, at most 7.9°, which brings chorus 2's and verse 3's wrists back to
    round 32's;
  - the hook's hold ending at 130.2, her release at 1.27 m/s (question 143).
  Every follow is unchanged but for that release.
- **Question 20 to the human: the reel at 348 (S11.8, "a lead's lips at her ear"),** with
  `renders/m5/scenes_review34/reel_352.5_stills.jpg`:
  1. **Round 34's step:** his left foot carried 41 cm to her right side, his face 21 cm from her ear. It reads as a
     whisper from her right side, but from his side he's bowed over her and it can read as a kiss. His wrists twist
     past the rig's limits, and with him stepping to her side, the connection she feels isn't quite what it was.
  2. **Round 33's lean without a step:** 34 cm, leaning toward her face, not reaching her ear.
  3. **The plan's fallback:** a fifth whip at 348, whose closed hold gives lips at her ear as the four whispers do
     (14–20 cm, her dance her own), with "Sugar... push" on the whip's way out.
  **Recommended: (3).** It's proven, its whispers already read, and the connection rule holds.
- **Question 142** (her palm 0.85 cm into his lower spine) waits on the answer: it exists only with the step.

## 105. 2026-11-29 — The whip at 348; whispers must never read as a kiss and his arms must stay natural (human, from human interventions 40; for M5)

- **The plan at 348:** WHIP 348 (eight beats to 356), then her anchor held 356–365, the freeze from 365.
  - S11.8's "a lead's lips at her ear" sits in the whip's closed hold, with the lead's lean alone (decisions 94, 102).
  - S12.1's "Sugar... push." falls on her way out (the whip's 5 to 7, 352–354).
  - The cut list's S12.1 now reads "Her slow way out of the whip".
- **Round 34's step and round 33's 348 lean are dropped.** `config/clone_rig_D.json`'s `half_step` comes out of solve D,
  and its whisper entry moves to the whip.
- **Two tests for every whisper from now on**, for the rig and the cameras:
  - it must not read as a kiss from any side or distance: the noses at least 25 cm apart, his face beside her ear, not
    toward her face;
  - his arms stay natural, inside the rig's shoulder and wrist ranges as the dance has them.
- **Round 34's question 142** falls away with the step.
- **Round 35:** solve D re-solved with the whip at 348, the whisper's lean in its closed hold, the clones placed, the
  final freeze as before, and the montage variants untouched (they end at 340).

## 106. 2026-11-29 — The camera plan's fifth pass taken; a leaving couple through the door; S4.7's eyes cropped and its camcorder kept; S8.2's clock to S8.3a if need be (agent, from production log 94; for M5)

Production log 94.
- **Taken** as the animatic's cameras: 77 shots on one clock, every hard constraint met but rule 2 in S5.2 and S5.6.
- **C31:** a crowd couple leaving at 124 walks out through the door behind her in S5.2 and S5.6 (rig round 36). The
  floor's thinning shows there, and rule 2 is met.
- **C32:** S4.7 is framed with his eyes out through the words ("his face out of frame").
- **C33:** S2.3 keeps her face.
- **C34:** S8.2 holds both the slot line and the clock if a wider or higher camera can. If not, the slot line stays in
  S8.2 and the 4:00 a.m. clock is S8.3a's.
- **C35 and C37:** accepted.
- **C36:** S11.4's keys hold her.
- **C38:** the camcorder's red light is required in S4.7.
- **S11.8** is re-searched on round 35's whip at 348, with the whisper tests of decisions 105: never a kiss from any
  side or distance.

## 107. 2026-11-29 — The look test's answer: the models draw hands, not the dance's grip; the rig's grip is fixed and the prompts name it (agent, from production log 95; for M5)

Production log 95; AI changes 29.
- **The human's question answered.** FLUX.2 and LTX-2.3 draw realistic hands in place of the Blender render's stiff
  ones, but they draw a handshake or a hooked clasp, not West Coast Swing's open connection (her fingers resting in
  his upturned palm). On a close, the lead's hand also changed skin. No take of the three passes every check.
- **The grip is fixed in the rig** (round 36): the open connection's grip at every two-hand and one-hand hold, his
  palms up and her fingers resting in them, his thumb light. It must hold in the closes S3.2, S4.2 and S6.4, and the
  Blender shots and the keys follow it.
- **Route (b)'s key and take prompts, from now on:**
  - the grip named at closes ("his palms up, her fingers resting in them; not a handshake");
  - the hands' skin named for each hand in frame;
  - S3.2's ring on the lead's hand;
  - "every dancer fully clothed" in the guardrail line (L7);
  - the couple placed first, and only the faces seen and not held described (L4, replacing decisions 83's "every
    dancer seen").
- **L2, L3:** a mid key wherever a flagged dancer first shows a face between the keys, held near the render
  (decisions 94).
- **L5:** gaps a close leaves dark are watched for drawn-in people. **L6:** the eye is the inserts' hand check.
- **L8:** the principals' own references (Lead 1, Lead 2, Partner 3) come before route (b)'s stage, as the Follow's
  do, to hold their ages.
- **Then the look test runs again on S4.2 and S3.2** on the fixed grip.

## 108. 2026-11-29 — West Coast Swing's grip at every joined hand: his cup, her fingers resting in it, thumbs out of the way, nobody grabbing (human, from human interventions 41; for M5)

- **The grip (rig round 36, every joined hand of every pattern, class, crowd and clones):**
  - **His hand:** a cup. The middle and ring fingers are curled (roughly 50–70° at each joint) to meet a thumb laid
    alongside, not across. The index and pinky stay straighter, pointing out a little (a softened 🤘). The palm faces
    up, or toward her in a raised hand.
  - **Her hand:** her fingers resting on his middle and ring fingers, hooked lightly over them into the cup. Her palm
    faces down, her fingers loosely curled, her thumb relaxed and away.
  - **Thumbs:** both mostly out of the way. His never closes over her hand, and hers never wraps his fingers.
  - **Nobody grabs.** No closed fist round a partner's fingers, no handshake, no interlaced fingers. Under a raised
    hand in a turn, her hand turns inside his cup, fingers to fingers, without twisting his wrist past its range.
- **Checked:** by eye at the closes (S3.2, S4.2, S6.4, the whispers' joined hands) and in the rig's audit:
  - her fingertips in contact with his middle and ring fingers;
  - no finger through a finger;
  - his thumb tip not over her hand;
  - both wrists within range, and the dance's standing checks unchanged.
- **Route (b)'s prompts** name the grip at every close: "his hand cupped, palm up, index and little fingers a little
  out; her fingers resting on his middle and ring fingers; thumbs relaxed; not a handshake, not gripping" (decisions
  107).
- **A standing safety rule,** like decisions 68's: neither partner ever grabs the other's hand. It goes into the dance
  standards.

## 109. 2026-11-29 — Rig round 35 taken: the whip at 348 with the lead's whisper; round 36 is the grip and a couple leaving through the door (agent, from production log 96; for M5)

Production log 96.
- **Proposals 214–218 accepted:**
  - solve D on the plan's whip at 348;
  - the whisper's lean of the lead alone in its closed hold;
  - the clone plan's cache key without the post-solve keys;
  - the review cameras.
  The human's tests are met: never a kiss from any side at 6 m or close, his arms within the dance's own ranges.
- **Question 145:** the main couple's draw stays early (0.49 beat). An early cue is what the human's rule asks, and the
  fix would push his hand over 1.3 m/s.
- **Question 146:** accepted. 342's last beats lead into the whip.
- **Question 147:** accepted, a near miss with nothing through.
- **Question 148:** S11.8's camera keeps her side and avoids his back-to-lens angles where their heads overlap.
- **Round 36:**
  1. **The grip (decisions 108),** at every joined hand of every couple (the class, the crowd, the clones, solve D and
     the montage). His cupped hand, her fingers resting on his middle and ring fingers, thumbs out of the way, nobody
     grabbing. Her hand turns in his cup under a raised hand.
  2. **A crowd couple leaving through the door** (decisions 106, C31): one of the couples leaving at 124, walking off
     the floor and out through the door behind her in S5.2 and S5.6. A couple whose dancers are dark-skinned meets
     rule 2 there. Nothing through anyone, on the door scene's clock.
  The follows' bodies are unchanged except their hands. Everything else is diffed against the archives (rounds 28–35).
- **The manifest:** the animatic keeps its process-id files outside the hashed folders (in `scratch/`), so
  `scripts/manifest.sh` can run cleanly while it works.

## 110. 2026-11-29 — The animatic's slice 2 taken; the door scene's inserts moved clear of the third dancer; the banner stays down; hands re-rendered after the grip (agent, from production log 97; for M5)

Production log 97.
- **Taken:**
  - slice 2, S5.1–S7.6, cut to the draft;
  - the props moved once in the hall (`config/ballroom.json`, `blender/ballroom.py`, the door's east hinge);
  - the featureless third dancer;
  - S1.1's door open to 0.95;
  - slices 1 and 3 re-checked (A19) and re-rendered where the committed rig or cameras moved under them;
  - every render now records its camera's hash and the rig pin, and `check` reports STALE.
- **A23:** the camera plan's next pass moves S5.3–S5.5 so the third dancer isn't between the lens and her hands, the
  coat or the handle.
- **A24:** the "Sponsored" banner stays down from S7.1 to the end.
- **A25:** S7.6's blue light stays without a visible source.
- **A26:** the door's card is part of the room.
- **A27:** after rig round 36, every shot with a joined hand about 12 px or more in frame is re-rendered.
- **S6.9a:** the back room is lit so the tapes read through the door's gap.

## 111. 2026-11-29 — The grip goes into the arm solve and may move the arms; the leaving couple waits by the rack (agent, from production log 98; for M5)

Production log 98.
- **Question 149: yes, the grip may move the arms,** with everything else in the bodies unchanged.
  - The human asked for the grip in the rig, as a safety rule (human interventions 41). So it applies in every span,
    the human's accepted span included. That is the one exception to decisions 76's "untouched", and the human hears
    it.
  - The joined hands' targets are redefined from the grip per pattern family: open position, closed hold, raised hand
    in turns and passes.
  - Both hands' places and finger angles are fitted against each other inside the wrist ranges.
  - Then every couple is re-solved: the class, the crowd, the clones, solve D and the montage.
  - **Checks:**
    - her fingertips on his middle and ring fingers;
    - no finger through a finger;
    - no thumb over a hand;
    - hand moves within 1.3 m/s, and no new arm or body contact;
    - the bodies below the shoulders unchanged.
  Two rounds, 37 and 38.
- **Question 150: (a).** A leaving dark-skinned couple (E04b) walks behind her in S5.2, waits by the rack in S5.6 as
  people collecting their coats, and goes out through the door after she turns back. Her blocking is kept.
- **Round 36's scaffolding is taken**, switched off (`config/grip_rig.json` absent).

## 112. 2026-11-29 — The grip corrected: his hand sideways as round a cup, her fingers in it from above (human, from human interventions 42; for M5)

- **His hand:** sideways, as if holding a cup.
  - The palm faces in: toward the line between the partners, or toward his other hand.
  - The thumb is on top, along the cup's rim, never closing over her.
  - The middle and ring fingers curl below to make the cup's bottom and far wall, with the index and pinky a little
    out (decisions 108's softened 🤘).
- **Her hand:** her fingers dropped into the cup from above, resting on his middle and ring fingers, her palm facing
  down or toward him, her thumb relaxed and out.
- **A raised hand** keeps the cup turned with his hand, her fingers in it as she turns under it.
- This replaces the palm-up reading of decisions 108 and 111 (and round 36's candidates). Round 37 fits this
  orientation. The rest of decisions 108 and 111 stands: nobody grabs; the grip may move the arms in every span; the
  bodies are otherwise unchanged.
- Route (b)'s prompt reads: "his hand held sideways like holding a cup, thumb on top; her fingers resting inside it;
  not a handshake, not gripping".

## 113. 2026-11-29 — The grip: one more round on the class, the raised hands included; the tilt and the gap taken for now; a dark-skinned dancer by the rack for S5.2 (agent, from production log 99; for M5)

Production log 99.
- **Question 151: one more round on the class first (round 38).** The grip does what the human asked at the hands, but
  it isn't installed while it leaves the arms worse than round 35. Round 38 fixes:
  - **his upper arm in the push's compression:** turned in past its limit;
  - **contacts:** the hands into the dancers' own hips, the palms into the partner's waist, the fingers deeper into the
    partner's lower chest;
  - **the snaps:** Lead 1's left elbow, 18.8 cm in one frame at 207.92 (verse 3), and the follows' elbows at the
    rotations' changes of partner (54.08, 150.04). All the round's single-frame hand and elbow jumps go too;
  - **wrists:** his over range in chorus 2 and verse 3, at round 35's counts or fewer;
  - **the whip at 107:** the draw back in its window. If that costs geometry, the draw stays 0.05 beat early and is
    noted (timing gives way).

  Round 39 then puts the grip on the crowd, the clones, solve D and the montage.
- **Question 152: no, the raised hands get the grip too.** The human's grip is for every joined hand, and a safety
  rule. Palm on palm with the fingers through each other is the hold the human called no good, and the turns are the
  moments most seen.
  - In a turn, her hand pivots on her fingertips in his cup, turning with her own arm, not with his hand. So her
    shoulder needn't follow his wrist.
  - His hand rises as high as the underarm pass's 10 cm over her head needs, as a lead raises his hand to clear her.
  - If an instance still can't be solved, the round reports which, and nothing is forced.
- **Question 153: the 30° tilt is taken for now.** The closes read as a cup, and square put her fingers into his on 1–2%
  of frames. The human corrected this hand once already, so the human sees the closes and may ask for it squarer.
- **Question 154: accepted.** Her fingertips sit about 1 cm above his fingers at the median: "resting", and not visible
  at the animatic's size. Route (b)'s prompts say "resting".
- **Question 155:**
  - **S5.7:** "heading for the door" is enough. They go out after its cut.
  - **S5.2 still has no dark-skinned dancer in view,** and the leaving couple can't reach it from 12 m. So a dark-skinned
    dancer is already off the floor by the rack before 124, and in S5.2's frame, clear of her path and of the door. They
    are getting into a coat or changing shoes. They come from the perimeter's pool: adult-reading, not figs 2, 8, 23 or
    43. They're a dancer, not a service role (decisions 69).
  - **The leaving couple** gets a simple coat mime at the rack: a reach, an arm into a sleeve. There are no props in the
    rig; the animatic may hang coats.
- **The review camera** for a close hold sits above or on the open side of the joined hands, not into a body.
- **Taken from round 37:**
  - the grip's code (221), the raised hands' fallback (222, now to be replaced) and the tilt (223), switched off until
    round 38 passes;
  - the leaving couple's walk (224);
  - the review renderer (225).

## 114. 2026-11-29 — The animatic's slice 4 taken; what camera pass 6 adds for it (agent, from production log 100; for M5)

Production log 100.
- **Taken:** slice 4 (S10.1–S12.4) on rig 3d23d4b, with S11.8 provisional, slices 2 and 3 re-cut, the banner down to the
  end and S6.9a's back room lit.
- **A29:** S10.6 stays a card until its generated hand is made in route (b), over the kit's clean frame.
- **A30:** camera pass 6 also computes S11.6 on the coat where A20 moved it. S11.5 keeps its stand-in camera until the
  corridor is made (it's a generated artifact).
- **A31:** the end card's 12 s and the silence under it are M7's.
- **A32:** the banner's sliver in S8.3a is fine.
- **A33:** camera pass 6 starts S11.3 and S11.6a on their own slot, and the edit's one-frame hold goes then.
- **The camera snapshot** in `config/m5_animatic.json` is dropped when pass 6 is taken.

## 115. 2026-11-29 — The camera plan's sixth pass taken, kiss-free over his eyes out of frame; S4.7's camcorder through S4.7a or an insert; S4.7b and S5.3 searched again; the doorman counts in crew space (agent, from production log 101; for M5)

Production log 101.
- **Taken:** pass 6's cameras, except the shots named below. The animatic's camera snapshot is dropped once S5.2 and
  S5.6 land, so nothing changes under a render.
- **C39: kiss-free is kept** (decisions 105, the human's rule: never a kiss from any side or distance). S4.7's "his face
  out of frame" (the cut list) comes from the edit: the animatic crops S4.7 so his eyes are out at every words frame with
  his mouth and her ear in. If the crop is more than about 1.7×, the animatic says so and the human decides.
- **C38: the camcorder's red light goes to S4.7a**, whose camera is re-searched with the camcorder in frame. If it can't,
  a one-beat insert of the camcorder takes a letter suffix.
- **C40:** S4.7's 17 of 39 words frames are accepted for the animatic. The whisper reads with his mouth at her ear, and
  the caption carries the words. The rig's lean stays as accepted (the lead's own, decisions 105).
- **C41: S4.7b is searched again.** 4 of 42 doesn't show the whisper. A tight close (long lens or crop), so the frame
  holds little but his mouth and her ear, kiss-free at every words frame and no more than one step back from that if
  nothing passes.
- **C42: yes, the clone couple in front of S11.8's hers is cleared** (a clone instance, not her partner).
- **C43:** S8.2's 24 mm is fine.
- **C44:** pass 5's S12.1 and S12.2a aren't kept, since solve D changed under them. S12.1, S12.2 and S12.2a stay on one
  side of the slot's line (the 180° rule), and the animatic re-renders them.
- **C45: yes, staged people count in the 2 m crew rule.** The doorman's mark is added to the check, and S5.6 and S5.7 go
  2 m off him when round 38 lands.
- **C46: the coat must show.** S5.3 is "She lifts her coat off the rack", with the envelope's corner in the pocket. It is
  searched again with the coat and the envelope in view past the third dancer, or with him placed where he doesn't
  cross them (a camera change first; a rig change only if none passes).
- **The other searches' kiss results** hold: pass 5's cameras read as a kiss in places, so the animatic's S4.7, S4.7b,
  S6.9, S7.2 and S11.8 re-render on pass 6.

## 116. 2026-11-29 — A correction: S4.7 on pass 6's camera reads as a kiss on her hairline, which my check and the plan's test both missed; whispers are searched for a visible profile (agent, from the animatic's S4.7 crop test and production log 102; for M5)

The animatic's crop test of S4.7 on pass 6's camera (`review/m5_s4_7_crop.jpg`, frames 2016–2054) shows, at about 2034–2037,
his lips against her hairline while she stands in front of him. I had told the human the opposite.
- **What I got wrong.** After pass 6, I reported that at no words frame do two faces point toward each other with noses
  close, "so none should read as a kiss". That check (`cam_review_p6.py`) compares noses, and the plan's kiss test compares
  his mouth with her mouth. Neither looks at his lips against her head. At 2034–2037 his mouth is 21–23 cm behind her
  head's middle from the lens, so only his mouth and chin show, at her hairline: a forehead kiss.
- **The other whispers may have it too.** My second check, `scripts/m5/cam_review_p6_lips.py` (his mouth over her head's
  11.5 cm disc, away from her ear), flags 4–10 words frames in each of the five. But it doesn't flag S4.7's 2034–2037,
  where his mouth projects close to her hidden ear, so it can't be trusted for the rest either. Only the render can say.
- **The whispers' test, for the cameras** (all five: S4.7, S4.7b, S6.9, S7.2, S11.8): at every words frame, his mouth is
  seen beside her head with a gap. That means:
  - his mouth's depth within 10 cm of her head's middle, so she doesn't stand between him and the lens;
  - his mouth outside her head's outline with hair, a disc of 13 cm at her depth;
  - the kiss test, the mouth at her ear and the crew rules as before.
  The check is re-run on the rendered words frames of each whisper before it is taken, by eye, not only by numbers.
- **A34 (the S4.7 crop): neither.** The 1.73× and 1.70× crops keep the problem. S4.7's camera is searched again.

## 117. 2026-11-29 — Round 38 of the rig: the grip held off, the raised hands go to the human's eye as candidates; the door scene's dancer and coat mime taken (agent, from production log 103; for M5)

Production log 103.
- **Taken:** the door scene's new dancer at the rack before 124 (figure 19) and E04b's coat mime. S5.2 has a dark-skinned
  dancer in view in the plan's camera, and S5.6 shows E04b behind her. The grip's code stays in, switched off.
- **Question 156: not installed.** The raised hands aren't the hold the human described: the fingers point up over the back
  of his hand and overlap it on 15% of raised frames.
- **Question 157: the raised hands go to the human with candidates.** Palm on palm was the dance's own hold, and the rig
  doesn't know what the human wants a lead's raised cup to look like over her. Round 39 makes closes of three options on one
  tuck turn and one underarm pass. No wrist limit is widened before that answer.
- **Question 158:** fix the two underarm passes at 8.1–9.5 cm from his head with her arm lifted a little, if it costs
  nothing else. Otherwise accept them as noted.
- **Question 159:** E04b's mime stays as it is, over S5.6's cut. Their walk-off at 124 isn't moved (decisions 113).
- **Question 160: the straightening looks ahead a few frames**, so overlaps and fingertip snaps fall together. If one has to
  give, overlaps of up to 4 mm are kept under 1% of frames, and snaps are not added.
- **Round 39:** the fixes above on the class not raised, the contacts with the partner's chest that are worse than round 35
  (fingers into Spine1 and Spine2), the single-frame wrist jumps, the whip at 107's 0.05 beat if it is cheap, and the raised
  candidates. The crowd and the clones wait.

## 118. 2026-11-29 — The raised hands settled: the tuck turn palm to palm, the underarm pass's cup sideways, its opening only very slightly down (human, from human interventions 43; for M5)

- **Tuck turns:** the raised hand is palm to palm, the dance's own hold. Decisions 113's "the raised hands get the grip
  too" and 117's candidate A for tucks are withdrawn for them. Only the overlaps are cleaned (no finger through a finger,
  nobody grabbing), and the arms stay as the dance has them.
- **Underarm passes:** his cup tips sideways with his raised arm, so its opening points sideways and only very slightly
  down. Her fingers hook up into it from below and rest on his middle and ring fingers. His thumb stays on the rim.
- **Other patterns that raise a hand:** the agent lists them and they come to the human with a picture. The dance's hold
  stays there until then.
- Route (b)'s prompts say, for a tuck turn, "their palms meet flat above her head, no interlacing, nobody grips"; for an
  underarm pass, "his hand held sideways like a cup above her head, her fingers hooked up into it from below".
- The cameras and the animatic are unaffected. The hands re-render with the grip's round, as decisions 110 A27.

## 119. 2026-11-29 — The camera plan's seventh pass: taken but for the five whispers, which are searched at 20–35° with the depth rule dropped and judged on rendered words frames (agent, from production log 104; for M5)

Production log 104.
- **Taken:** S4.7a (the balcony side), S5.2, S5.3, S5.5's crew check, S5.6, S5.7, S12.1, S12.2 and S12.2a's side and the
  doorman's place in the crew check and the raster. The config is committed whole, with the whispers' cameras marked
  provisional here: the animatic doesn't read them.
- **The whispers (S4.7, S4.7b, S6.9, S7.2, S11.8):** none of pass 7's five cameras is taken. The depth rule of decisions 116
  is dropped: it forced 42-66° down. The rule that stays is his mouth outside her head's outline (13 cm with hair) at every
  words frame, or with the fewest frames that can't (named), the kiss test, the crew rules, and rule 2. The search is at
  20-35° elevation, with her face readable if it can be. Two candidates a shot go to the animatic, which renders every words
  frame. I judge them by eye; the human sees the ones I can't decide.
- **C47:** rule 2 isn't waived. The whispers find a camera with a dark-skinned dancer in the background: among the crowd,
  at any size.
- **C49:** both clone couples in front of S11.8's hers are cleared.
- **C50:** S4.7a keeps the balcony side. The light is too small to see, so the animatic draws the camcorder's red dot, blinking
  twice, tracked on the camcorder in the picture (as REC is in S2.2).
- **C51:** S5.3 is enough for the animatic.

## 120. 2026-11-29 — The whispers' cameras taken, and a one-beat undercurrent insert over each doubtful middle (human, from human interventions 44; for M5)

- **Cameras taken into the plan:** S4.7 B, S4.7b B, S6.9 A, S7.2 A and S11.8 A, from `scratch/m5_whisper_candidates/`.
  - S7.2 A has no dark-skinned dancer behind (C47, decisions 119), only Lead 1, who is dark-skinned and in view throughout. Kept.
- **Inserts, each one beat, over the middle frames the human saw as doubtful:**
  - **S4.7** gets a camcorder insert, its red light blinking twice (the undercurrent's red light), over about 2033-2046.
    It takes the next free letter (S4.7d).
  - **S6.9's** S6.9a (the tapes) moves over about 3960-3972. Its position is set on a beat.
  - **S7.2** gets a new insert, the man writing in a notebook out of focus at a corner table (its undercurrent).
  - **S11.8** gets a new insert, the folded notes spilling from his pocket, all unopened (its undercurrent).
  - The words keep running over the picture. S4.7b needs none.
- **S4.7a:** the red light is carried by the S4.7d insert, so the drawn dot of decisions 119 C50 isn't needed there.
- **Guardrails:** the notebook man is an ordinary adult figure, no writing readable. The notes' paper shows nothing readable.

## 121. 2026-11-29 — The camera plan's eighth pass taken; the inserts on half-beat starts; S11.8's side accepted (agent, from production log 106; for M5)

Production log 106.
- **Taken:** the five whisper cameras and the four inserts (S4.7d, S6.9a, S7.2a, S11.8a), with the plan at 81 shots and no
  hard fails.
- **C55: S11.8 stays on the -Y side.** The cut from S11.8 to S12.1 crosses the slot's line, with the S11.8a insert inside
  S11.8 and the couple turning through it. The human accepted S11.8's camera; changing it, or moving S12.1-S12.3 to
  the other side, costs more than it gains. The animatic's cut is watched at the join.
- **C56: half-beat starts stay,** so each insert covers the frames the human saw as doubtful.
- **C57: fig 0 stays** as the man with the notebook: adult, light-skinned, from the perimeter's pool.
- **For the animatic:** the staging of S7.2a (chair, table, pose, notebook, focus) and S11.8a (seven plain folded notes,
  the pocket's place and the fall's timing) is in the plan's `edit_inserts.<shot>.staging`. The rig is unchanged. The notes'
  fall is the plan's proposal, to be judged by eye. Nothing on paper is readable.
- **A slip of the lead's:** `renders/m5/cameras/_var/`, eight variant stills of the camera agent's, was deleted, not
  archived, when this pass was committed. The rule is that nothing is deleted. They were the agent's own working stills
  (no manifest entry was committed for them), can be rendered again with `blender/m5_camera_stills.py`, and nothing uses them.

## 122. 2026-11-30 — Round 39 of the rig: the raised hands as the human described them; one more round before the class grip is installed; the free spin to the human (agent, from production log 107; for M5)

Production log 107.
- **Taken:** the raised holds (the tucks palm to palm, the underarm passes' cup sideways with her fingers hooked up from
  below) and the low hold's cleaner fingers, in the rig's code and its config, switched off.
- **Correction, the agent's:** the finger distance of rounds 36-38 missed fingers crossing between the points it sampled, so
  their counts were a little low. It is exact now: low overlaps over 4 mm: round 35 98.6%, 37 3.2%, 38 1.75%, 39 1.20%.
- **Question 164: not installed yet.** Round 40 takes the class's remaining faults, then the grip goes to the class, and
  round 41 to the crowd, the clones, solve D and the montage. The targets:
  - the underarm passes' fingers into fingers: 5% of raised frames or fewer, none over 6 mm (now 8-19%, up to 17);
  - the two passes where her arm goes into him (chorus 1 at 70, verse 3 at 210): none, as round 35;
  - her fingers into his chest in the whips at 3.3-4.0: no deeper than round 35 plus 2 mm (verse 1 1.3, chorus 1 1.2, rotation
    1 1.1 cm). Try turning her hand across him, not toward him;
  - elbow steps and shoulder frames within 2 of round 35 per span; the two hand moves over 1.3 m/s, the 12 new fingertip steps
    and the new verse 3 hand jumps gone if they can be;
  - the whip at 107 stays 0.05 beat late (timing gives way).
- **Question 161 (the passes' hold):** right, as the human described it. 8-19% isn't good enough to install, hence above.
- **Question 162 (the chest):** next: her hand across him in the whip instead of toward him.
- **Question 163 (the free spin):** asked of the human with a picture (`renders/m5/scenes_review39/grip_spin_46_before_after.jpg`).
  Until they answer it keeps the dance's hold.

## 123. 2026-11-30 — The shirt fix on; the insert stills taken with a lamp for S7.2a; S6.9 and S7.2 wait for the grip (agent, from production log 108; for M5)

Production log 108.
- **Taken:** the skin push (17 mm for Lead 1, 14 mm for the others), on for every render from now on. It is a fixed rest-space
  displacement. The Follow's collar sliver in S6.2 is a known defect. The other dancers' sweep (Lead 1's other shots, the
  clones, solve D's Lead 1, the montage variants, the door scene's Follow) is run before the re-renders of slices 3 and 4.
- **S7.2a:** a small warm practical (a table lamp) lights the man, dim and out of focus, so he reads as a figure. No
  exposure change. Nothing written is readable.
- **S6.9 and S7.2 (A27): their joined hands are over 12 px,** so they wait for round 40 and 41 like every other shot with
  hands. The inserts without hands (S4.7d, S6.9a, S7.2a, S11.8a) are rendered now. Slice 2's corrected cut waits for S6.9 and
  S7.2.
- **The inserts' blink (S4.7d)** is checked in motion over its 20 frames before it is taken.

## 124. 2026-11-30 — The inserts taken as rendered; S12.1's camera searched again for her being clear; the rest of the push's sweep (agent, from production log 109; for M5)

Production log 109.
- **Taken:** the four inserts, laid over their main shots in the edit. The main shots themselves re-render later.
- **A36: S12.1 is searched again** (a small camera pass) so the Follow isn't covered by his back at 7079-7094. It stays on the
  side S12.2 to S12.3 have. If none passes, it stays as it is.
- **A37: accepted.** The couple turns during S11.8a's 20 frames, so the order swaps coming out of the insert.
- **The push's sweep:** S11.8's solve D, the door scene and S1.3 are clear. The small marks that remain (clones in S8.4, the
  Follow in the montage variants, the Follow's collar in S6.2 and S2.1) are known defects, judged by eye as collar edges
  or too dark to judge. They go to the re-render list to be looked at at full size.

## 125. 2026-11-30 — S12.1 keeps pass 8's camera; the arc is rejected (agent, from the animatic's test and production log 109; for M5)

- **The test:** the animatic rendered S12.1 on the searched arc, on the arc's first frame held, and on pass 8's camera
  (`review/m5_s12_1_test.jpg`, `_x15.jpg`; the arc's half-speed video in review/m5_s12_1_arc_half.mp4, git-ignored). I looked at the strips.
  - The arc opens with his sleeve across her face, the bottom of the frame takes their feet, the hall and the clones are
    gone, and she looks sunk into the floor from about 7111 to 7135. Its rendering is 0.0 m off the rig.
  - The old camera hides her behind his back for about half a second (7087-7099) and then she steps out with the hall
    behind her. It reads as "her slow way out of the whip", so it is kept.
- **S12.1's entry in the plan is HEAD's again** (restored by the lead with `git checkout`), and the arc's files are in
  `archive/m5_cameras_superseded/S12.1_arc/`. The camera agent restores the rest of the shot's files to pass 8's hashes.
- **Also found by the animatic:** her fingers go into his sleeve at 7079-7091 (pale patches on the striped sleeve at 7091),
  a rig contact that goes to round 41 (solve D's whip at 348-352), where the hands are re-solved anyway.


## 126. 2026-11-30 — Round 40 of the rig not installed: its hands don't touch; a short seating round first (agent, from production log 111; for M5)

Production log 111.
- **Taken in the code, off in the config:** the passes' exact planner, the whip's hands out in front, the arms' plan, his wrist
  before her hand. `config/grip_rig.json` stays absent.
- **Correction, the agent's:** I accepted the low hold in rounds 38 and 39 on overlaps and stills and never measured whether the hands touch.
  They hover: a median gap of 2-10 mm in the shots that are hands (S6.4, S6.8, S3.2). Her fingers "rest on" his (human interventions 41),
  so a gap is a fault, not a safe side.
- **Round 41, part A (class, 1.5 hours):** seat the hands.
  - the low hold, fully held: gap -2 to +2 mm (surface to surface, 17 mm between bones) at the median in each of S2.2, S2.8, S3.2, S3.2a, S4.2, S4.3, S6.2, S6.4,
    S6.8 and S7.4, over 5 mm in 10% of the fully held frames at most, with overlaps over 4 mm staying at 1.5% or under;
  - S3.2a's thumb step at frame 1330 gone; the other new hand steps stay as they are (out of every frame, question 166);
  - her thumb in the passes within 45 degrees of rest at its base (question 165: run z1's way, its extra elbow fail and jump fixed or shown
    to be out of frame with `scripts/m5/rig_residue_seen.py`);
  - the whip at 107: the draw leads her curve by 0.25 beat or more, as round 39 (now 0.2);
  - her forearm on her own head (question 168): listed by shot where the head is over 60 px tall, and lifted where it is seen;
  - question 167 (verse 3 at 210): accepted, out of every planned frame.
- **Then part B:** the crowd, the clones, solve D (S12.1's sleeve at 7079-7091) and the montage on the same grip.

## 127. 2026-11-30 — Round 41 part A not installed: the low hold is seated to the wrong distance; a short part A2 (agent, from production log 112; for M5)

Production log 112.
- **Taken in the code, off in the config:** the seat's closing (`seat.touch`), the low-hold curls, the raised hands' lift for her
  own head, `arms.late`, the 107 whip's cue.
- **Correction, the agent's:** the 17 mm "touching" distance between finger bones in my scripts and briefs was a guess. On the meshes it is about 12 mm.
  Question (c): the seat goes to 12 mm (skin on skin).
- **Question 169 (the thumb's reference):** a free hand's. The thumb in a hold stays within 60 degrees of a free hand's thumb at its base, its relaxed pose
  in the grip 45 or less, if the overlaps hold; otherwise report it and keep 60 and 75.
- **Question 170 (seat the raised and arriving hands):** no. S3.2, S2.8 and S6.2's gaps were the fingers-only measure on palm-to-palm
  tucks; the palms touch. S3.2's fingers crossing near 1290 is a real fault: fixed if it's cheap.
- **Part A2** (an hour): the seat at 12 mm, the thumb, S3.2's 1290 crossing, then the closes from the class solve with `blender/grip_mesh_check.py`.
  Part B follows if it passes. Accepted as in A: 210, the 217 pass (out of every frame), 86's overlap, the 40 elbow steps.

## 128. 2026-11-30 — Round 41 part A2: accepted but for two things, a last short pass (agent, from production log 113; for M5)

Production log 113.
- **Accepted:** the seat at 12.5 mm (fingertips on fingertips; at the skin within 0-4 mm in the four held close-ups; a thin gap from one side in S3.2), the thumb at 45 relaxed and 60 at most from a free hand's
  (question a: 36 pass frames at the 17 mm scale, but the skin-scale raised overlaps fell from 70 to 66), the two new 7 mm chest frames (2 and 3 frames), 1442's one keypoint in S4.1 unless it's cheap.
- **Question b (the whip's contact on his index):** the whip hold's touch aims at his middle and ring fingers, as human interventions 41 says, where it can without a bigger gap.
- **Question c (S3.2's crossing at 1290):** yes, 25 minutes. It's the insert of the hands and the signet ring, so it is seen.
- **Then the grip is installed for the class** (part B follows): the crowd, the clones, solve D and the montage.

## 129. 2026-11-30 — The grip is installed for the class (agent, from production log 114; for M5)

Production log 114, human interventions 41-43.
- **Installed:** round 41's class with the cup (config/grip_rig.json). Human interventions 41's hold for low hands, 43's raised holds (tucks palm to palm, underarm passes hooked up from below).
- **Accepted faults, stated:** S3.2a's first frames (1300-1303) his fingers into her hand by up to 12 mm; the whip hold's contact on his index finger and 3.8 mm inside at 2018; the underarm passes' skin overlaps
  (36 frames at the 17 mm scale); fingers at his chest for two whip frames in rotation 1 and three in verse 2, 7 mm; a thin gap on one side of S3.2; the free spin's hold as the dance's until the human answers.
- **The animatic's pinned rig** (3d23d4b, before the grip code) doesn't read the new config, so nothing it has rendered changes.
- **Part B (round 41):** the crowd, the clones, solve D (S12.1's sleeve at 7079-7091), the montage, the freeze and the door scene, re-solved on the same grip; every export that has hands.

## 130. 2026-11-30 — Round 41 part B not installed; the whip's folded arm is a fault in the installed class (agent, from production log 115; for M5)

Production log 115, human interventions 18 and 41.
- **The class of decisions 129 has a fault I missed:** in the whip's closed hold her right arm folds to 16-20 degrees at shoulder height, elbow up and behind. It stays installed until part C replaces it, and nothing is rendered from it or re-pinned to it.
- **Option B** (her_palm_m 0.0235, the clones' tuck apart) for the clone floor, D, freeze and montage, in one config with the class by `her_palm_spans`.
- **S12.3's hold** on B is accepted: skin touches, his index on her palm.
- **The prelude's class** waits: the grip makes its hands lag more at 248-266.
- **Correction to 127 and 129:** S2.8's and S6.2's palms were not looked at when 127 said they touch. Measured now (log 115): S6.2 opens to 10 mm at 3155, a known small fault. S3.2a's 1300-1303 is 88 px, as 129 assumed.
- **New standing check:** `scripts/m5/wing_check.py` on every rig round: no joined arm under 25 degrees, and elbows not above their old heights in a closed hold.

## 131. 2026-11-30 — Round 41 part C not installed: the arm is right, the hand isn't in the cup (agent, from production log 116; for M5)

Production log 116, human interventions 35, 41 and 42.
- **Accepted:** the closed hold moved out and lower (her elbow low, no arm folded under 25 degrees), the passes' wings at 394 against 336.
- **The lean goes last** (`lean_last`): human interventions 35 says her motion and the joined hands are the same with and without a whisper. With the grip solved on the leaned lead, her hand moved 3 to 4 cm (2.7 cm in chorus 1's tail as installed under decisions 129). Nothing has been rendered from that class.
- **A touch means her middle or ring finger on his middle or ring finger** (`scripts/m5/seat_check.py`, on every rig round from here). Contact on his index tip, accepted in 128 and 129 for the whip, no longer counts.
- **Not installed** until the whips' hands rest in the cup (85% of the joined frames) and the leaning leads' elbows don't snap (7108 in S12.1). Part D.

## 132. 2026-11-30 — The free spin: styling for some, the open position for the rest (agent, from human interventions 45; for M5)

- **What the rig does now** (the installed verse 1, lead4 and follow4, the pattern at beat 46): he lets go at about 4.3; his left hand then hangs by his side (39 cm below his shoulder, 9 to 10 cm forward of it) from about 4.9 to 6.4 and comes up as her hand is taken, at about 7. No invitation and no styling. S2.7 shows it (her figure and his about 780 px tall by projection, at 985 to 1015), and S2.8 its end.
- **To build (round 41 part E, after D):** before the release, the tuck's palm to palm; after it, a lead who isn't styling brings his left hand to the open position's place (the cup, sideways, at her hand's height) soon after the release and holds it there until she takes it, his frame facing her; a lead or a follow who styles does it inside the spin's free window and is back in the open position before the take. The take itself, the feet and her spin don't move. Unhurried (human interventions 9 to 12).
- **Who styles:** the more experienced, by the rig's own dancing level (`config/dance.json`), some and not others; both roles; small enough that no hand comes near a face.
- **There is one free spin in the whole class and none in the crowd,** so there is no variety to see. Some tuck turns in the class (and the crowd, where the footprint is a tuck's) become free spins: he lets go instead of leading the turn under the raised hand, with the same steps at the same counts. Not the main couple's where a planned camera's shot is about the hands.
- **His palm's 30 degree tilt** in the low hold stays until the human answers.

## 133. 2026-11-30 — The whip's hold: his right hand on her back, not the joined hands (agent, from human interventions 46; for M5)

- **Corrects 131:** the seat target in the whips (85% of frames with her fingers in the cup) is dropped. 131's other point stands for the open low holds.
- **His right hand floats** (`scratch/m5_review/r41b/backhand_close.py`, `back.jpg`, `backall.py`; skin, six frames of the class on part C's solve): palm bones 55 to 76 mm off her skin, at best his thumb and one or two fingertips touching, in verse 1 (856, 868), chorus 1's tail (2038, 2048, 2212) and verse 3 (4130). By joints, all 17 of the class's whips in round 40 have it 12 to 17 cm behind her spine line at 0.65 to 0.79 of the way from her hips to her neck. The grip and the whispers' lean didn't do it. I hadn't checked that the hand touches in any round since 19 (decisions 29 to 30), only its overlaps.
- **To fix (part D):** the palm flat on her back, slightly above the small of it, his fingers relaxed along it. Both people's bodies, feet and her hands unchanged.

## 134. 2026-11-30 — The end card's 'Dance' line (agent, from human interventions 47; for M7)

- **What the logs support:** the rig is a Blender simulation of two springy bodies with the patterns written as code and the human's notes applied (production log 1 on, human interventions 9 to 46). I found no video, motion capture or pose tracking of a real dancer in the logs (searched by keyword, not read end to end), no motion-file import in `blender/` or `scripts/`, and no motion file (.bvh, .fbx, .amc, .c3d) in the project. The reference photos are of a ballroom (human interventions 5).
- **What they can't support:** a claim about the generated picture. LTX-2.3 and FLUX.2 draw it over the simulation, and what they were trained on isn't known to us, so the line is about the dance and the 'Video' line names the models (M7).
- **Wording** (remotion/src/components/Cards.tsx): "an original simulation in Blender, built by Claude and corrected by the creator; no video, motion capture or pose tracking of real dancers".

## 135. 2026-11-30 — The whispering leads' right arm is rendered away from the exported joints, since round 33 (agent; found by the animatic's agent; for M5)

- **The fault:** the whispers' lean (`config/whispers_rig.json` lean.keep_shoulders) puts his right shoulder back by moving the bone, and the rig keys rotations only (`dance_body.Rec`; the hips' location alone), so the built rig loses the move. Checked on part C's solve, every fourth frame, every class dancer's shoulders, elbows and wrists (`scratch/m5_review/r41b/rig_vs_kp.py`): verse 3's lead1 up to 17.4 cm (4003 to 4167), chorus 1's tail's lead2 up to 16.1 cm (1992 to 2260), everyone else 0.0. Chorus 2's lead1 (17 cm) and D's lead1 and clone lead (11 to 15 cm) are the animatic agent's numbers. The joints are wrong as well: his neck to right shoulder, 18.3 cm, runs 10.3 to 23.9 cm in the whispers (round 40, installed and c3 alike).
- **What it touches:** the animatic's "0.0 m off the rig's joints" compared joints with joints, so it says nothing about that arm in S4.7, S4.7b, S6.9, S7.2, S11.8 (and maybe S12.1's first frames). The whispers the human accepted (human interventions 44) were the rendered pictures, so they stand as seen. My joint tests for the whispers since round 33 don't hold for his right arm, and the log 116 and decisions 133 skin numbers in the lean frames mix two faults: the mesh is a further 5 to 11 cm off her back there than the planned claw.
- **To do (part D):** the shoulder girdle by rotation only, his arm solved again from the leaned chest, his palm on her back; the built rig checked against the joints in every rig round and in the animatic's `check` (under 0.5 cm).

## 136. 2026-11-30 — The door scene's re-render taken; S5.6's door stays closed (agent, from production log 117; for M5)

- **A40:** S5.6's door is closed: her hand is on the closed handle until beat 139.1. S5.2's opens for the dancer by the rack and is closed again before S5.5.
- **A39:** S12.1's opening stays with the camera plan. **A41:** the whispering leads' right arm goes to the rig's part D before any install (decisions 135), and `check` fails a shot whose built rig is over 0.5 cm from the joints.
- **The phone** in S5.5 and S5.6: a phone's size, face down on her fingers, at least 3 cm from the cuff and the wrist in every frame, with a soft glow on the buzz (the cut list's "face-down in her other hand, buzzing").
- **S5.7 and every class, crowd, clone and whisper shot** wait for the re-pin.

## 137. 2026-11-30 — Round 41 part D not installed: in the whip's hold his right arm goes under her left arm (agent, from production log 118; for M5)

Production log 118, human interventions 18, 35 and 46.
- **Corrects 34 (question 82) and the review notes since round 23:** his arm doesn't run under hers in our whips. It runs over and through it, in every whip of round 40, the installed class and part D. I'm taking "under, hers resting on his" as how a closed hold is danced; the human has been told and can say otherwise.
- **To build (part E, gated on chorus 1's tail first):** his arm under hers, the palm 8 to 11 cm left of her spine line at 104 to 111 cm, fingers no more than 30 degrees down, wrist bend 40 or less (45 in S2.5); her left arm on top, her hand resting on his upper arm or shoulder, not in front of a face; no arm through an arm as the hold forms and lets go.
- **The joined hands still meet:** human interventions 46 frees the cup's direction in that hold (sideways opening inward to upright). His left hand moves up to her fingers, not hers down.
- **Accepted:** `lean_shoulder` (the girdle by rotation only; the built rig 0.0 cm off the joints), `lean_ease` (D's one-frame elbow snaps 0 by the agent's count), D's head 0.69 cm from installed (up to 1.0).
- **The limits for part E:** one-frame elbow steps no more than 8 in the class and none in the whips' shots, hand jumps no more than 3, shoulder-range frames no more than round 40's 125, hands over 1.3 m/s no more than 8, her arm folded under 25 degrees 0.
- **S2.5's couple isn't moved.** **The crowd isn't solved** until part E's hold is taken. **The free spin** (132) becomes part F.
- **New standing check:** `scripts/m5/whip_arms.py` on every rig round.

## 138. 2026-11-30 — Round 41 part E taken as the hold, not installed: the way in and out has two faults; part F (the free spin) planned, its gate next (agent, from production log 120; for M5)

Production log 120, human interventions 18, 35, 45, 46; decisions 132, 137.
- **The closed hold is accepted** (his arm under hers) on all 20 holds and D's two. Not installed until its approach is fixed.
- **To fix before the final solve:** his right hand's fingers eased in and out (one-frame snaps now 42, to be 0); her left arm keeps its bent shape until count 1.8 and lands on his arm from above at 2.8 to 3.0, never a straight arm reaching, about 1 m/s; every span from one config.
- **Accepted limits:** hands over 1.3 m/s 10 (my limit was 8; all 1.31 to 1.35); forming gaps of 4.4 and 4.7 cm; 136 cm for her elbow at 1477; thumbs 29 to 36 mm in folds of follow5's loose shirt; his palm on follow3's hair; the hold's bend to 50 (S2.5 54). S6.9's 4.5 at 3951 and D's 3.7 at 7024 to 7031 only if quick.
- **Corrects my gate 2:** I accepted the tail having looked at the holds only. Both faults were in it.
- **New standing checks:** `scripts/m5/kinks.py` on every rig round, and an arm's change is looked at from two counts before it to two counts after.
- **The free spin:** nine of the class's 27 non-main tuck turns as listed in the log, plus beat 46's; released at chest height; the take at 5.5 to 6.4; in a tuck only the free arm styles; follow1 styles at 60 as well; a third of the crowd's 92, seeded, none within 2 m of a planned camera. Two tuck free spins and a styled lead are looked at before anything else is solved.
- **Order:** the gate (tail and three windows), then the class, D, the clone floor and the crowd once, from one frozen copy; then the install.

## 139. 2026-11-30 — Part E's third gate taken; the final solve runs without another (agent, from production log 122; for M5)

Production log 122; decisions 137, 138; human interventions 43, 45.
- **Taken:** the approach and release by counts, the eased fingers, the collarbone's turn limited, his left hand's rate in `cup.meet`, the gap of 5.8 and up in the gate's whips.
- **The tuck free spin's height:** chest height, 125 to 135 cm, not the plan's raise of 0.55 (141 cm, a hand 11 cm from a nose). Palms facing each other if it can be done in 25 minutes, else his palm under hers as solved.
- **Accepted:** up to 1.6 m/s for the free spins' hands only; lead2's kinks at 2016; the few listed elsewhere in the draft.
- **Then:** the class, D and its variants, the clone floor, the crowd (42 groups), the freeze, the montage and the door exports from one frozen copy and one config, overnight; every whisper's lean against no lean on it.


## 140. 2026-12-01 — Round 41's final solve taken and INSTALLED: the class, the last section, the clone floor and the crowd (agent, from production log 123; for M5)

Production log 123; decisions 129, 132, 137–139; human interventions 41–43, 45, 46.
- **Installed:** 214 files and `config/grip_rig.json` (`final2`, 0c474c94daf0); `blender/dance.py` 86644217ca0e, `dance_body.py` b4b163df8f93. What they replace is in `archive/m3_dance_round41a/`. It ends the ban on rendering from or re-pinning to the installed class (decisions 130).
- **`final2` is taken.** The agent changed the config after the freeze, for six crowd whip holds, without asking; it said so, and I re-solved all eight class spans under it: identical. The crowd groups solved from `final` are kept in scratch.
- **Accepted:** the tuck free spins' palms at 120 to 131 cm (my limit was 125 to 135); free-spin hands up to 1.75 m/s (my limit was 1.6: two in the class, seven in the crowd); hands over 1.3 m/s 19 in the class; the crowd's right elbows; one hand to a nose at 11 to 14 cm in beat 46's spin (it was reported as 26 before).
- **The crowd now holds hands as the class does** (its installed grip was a fist).
- **The faults in decisions 129 that stand:** S3.2a 1300 to 1303; the underarm passes' overlaps; 2+3's chest frames; the pass at 210; the hand steps at 603, 1442, 1941; S6.2 at 3155; S8.4's tuck at 4935 and 4938.
- **Still to be confirmed by the human:** the closed hold's arms (his under hers), his palm's 30 degree tilt, the free spins' styling and number.
- **Next:** the crowd's poses, the rig re-pin, the animatic's 67 re-renders; the whispers' words frames by eye; the look test with the grip prompts.

## 141. 2026-12-01 — The prelude is not re-solved: S1.1 to S1.3 stay off the grip (agent; for M5)

Decisions 130, 140.
- **Corrects 140:** it says the class is installed; the prelude's class and crowd (frames 0 to 321) were not in the solve, and I didn't list that when I reported it. They are the pre-grip exports.
- **Found:** in the installed prelude, arms swing up to 58.7 cm in one frame at 249 (follow6's left elbow; every follow but follow0 over 6 cm a frame in 248 to 266; the leads up to 17), from the waiting pose to the first count, since round 32. My checks ran on the eight spans only.
- **Not seen:** S1.1 (0 to 163) and S1.2 (164 to 242) end before it and show the dancers small; S1.3 (243 to 321) shows the rack and the tables, no dancer (looked at, 12 frames of 243 to 266).
- **Kept:** S1.1 and S1.2 as rendered; S1.3 again for the hair only. A new camera on the floor over 243 to 321 needs the prelude re-solved first, with the swing fixed.

## 142. 2026-12-01 — The animatic's re-render on the installed rig taken; five fixes before the slices are final (agent, from production log 124; for M5)

Decisions 119 C47, 120, 140, 141. Production log 124.
- **Taken:** 70 shots and S1.3 from 61ff588, the four slices' edits, and `rig_vs_joints` comparing the freeze.
- **The cut from S6.8a to S6.9 moves four frames early** (S6.8a 3842 to 3938, S6.9 from 3939), because his lean puts his mouth on her hairline in S6.8a's last frames. The camera plan checks the number. The cut falls 0.13 s before beat 197; the word "Cancel" still starts in S6.9.
- **S12.1 gets a new camera** (A39): its opening reads as a kiss on the head, then his back hides her, with his head out of frame. His mouth must be outside her head's outline until the lean is out.
- **S4.7 and S4.7b keep their positions** (the human accepted the whispers from there) and get a lens and an aim that bring a dark-skinned dancer's face, or bare arms and hands, into frame. C47 isn't waived, and trousers and shoes don't meet it.
- **Lead 1's thumb through her sleeve** (S7.2, S11.8) is fixed in the animatic's dressing: the thumb folds against his index finger for those frames, from a config, and the built-rig check skips only those joints. It is a fault of the rig's way into the hold, which a later rig round can take over; a class solve for one thumb isn't worth it now.
- **A new sweep:** one person's skin through a partner's clothes, every shot. No check has ever tested it.
- **S2.5 is not changed.** It is as the human accepted it; frames 832 to 834 are named to them.
- **The slices go to the human now,** with these faults listed, and again after the fixes.

## 143. 2026-12-01 — The ninth camera pass taken; his hand through her arm on the way into every whip goes to the rig (round 42), and the re-renders wait for it (agent, from production log 125; for M5)

Decisions 119 C47, 121 C55, 140, 142. Production log 125.
- **Taken:** S6.8a 3842 to 3938 and S6.9 from 3939; S12.1 on candidate A; S4.7 and S4.7b from the accepted places at 60 mm. The 69 and 63 mm cameras are kept in scratch in case the human wants the whisper larger.
- **C55 again:** the line is crossed once, now at S12.1/S12.2.
- **Found while fixing the thumb:** his whole right hand goes through her left upper arm on the way into the hold. The animatic agent's meshes: the palm's edge up to 51 mm inside at 4099, 38 mm at 7032. My joints (`scratch/m5_review/r124/hand_in_arm.py`): the nearest bone of his hand to her arm's bone is 0.4 cm at 2012, 0.4 at 3940, 0.3 at 4102 and 0.3 at 7033, 1.9 at 837. I measured six whips, the five whispers' and S2.5's; it is in all six, worst in Lead 1's three. The other couples' whips and the crowd's are not measured yet (round 42 lists them). No check tested his free hand against her arm.
- **Corrects 142:** folding the thumb in the dressing hides it from today's cameras and moves where it comes out. It is a stand-in. Round 42 fixes the hand's path in and the thumb in the rig, with the hold itself, her motion and everything outside the whips unchanged. Gate on the whips at 203 and 348.
- **Held:** the seven re-renders, since all of them but S4.7b's later part and S6.8a's start are whip frames and would be rendered twice. The sweep for one person's skin through a partner's clothes goes on, and feeds the gate.

## 144. 2026-12-01 — Her left fingers sunk in his arm in the hold join rig round 42; the partner sweep is a standing check (agent, from production log 126; for M5)

Decisions 138, 139, 143. Production log 126.
- **Corrects 138 and 139:** the closed hold I took has her left fingers inside his upper arm for its whole length, in all six whips measured. Stills from the front, the side and behind hide it under the sleeve.
- **Round 42 also** lays her palm and fingers on the outside of his arm: no finger over 5 mm inside, and touching. Her finger joints may change in the whip's window; the rest of her stays, and with and without the lean she is identical. The way in and out is checked both ways round.
- **Standing checks from now on:** his free hand and her free hand against the partner's arm, shoulder and ribs (both ways, frame by frame), and `scripts/m5/skin_through.py` on every rig install and re-render.
- **Asked of the rig agent, not fixed yet:** S2.1 444 to 449, S3.2 1264 and 1265, S2.1 506 to 510, S6.2 3193 to 3199.
- **The rest of the 56 hits** are handholds and raised hands under about 60 px: kept.
- **`timing/shot_times.json`** says 3943 where the plan says 3939. Nothing reads it there. `scripts/shot_times.py` would write 3943 again, so it gets the plan's `edit_cuts` before anyone re-runs it.

## 145. 2026-12-01 — The second look test: no take taken; what route (b)'s close shots need at M7; the rings are modelled now (agent, from production log 128; for M5 and M7)

Decisions 94, 107, 112, 118. Production log 128.
- **The answer to "do the models draw the grip":** yes where a keyframe holds the rig's hands (16 of 16 keys, and all three S4.2 takes), no where it doesn't. Naming the grip in the prompt doesn't make it. No take passes: the crowd behind is redrawn between keys (skin, sex, age), the turn's facing is wrong, and one take breaks the wound rule.
- **Route (b)'s rule for closes, from here to M7:** a key at every change of hold, joined hands held near the render, nothing named that is out of frame, mid-turn keys. Not more than that now: another round waits until round 42 is installed, since S4.2's seat changes with it.
- **At M7, first:** a hold of 0.65 to 0.75 on S4.2 (0.5 gives Blender's waxy hands), and the couple generated over Blender's own soft background, which would end the crowd's recasting in closes.
- **The hold's reach for dark-skinned and mixed-role dancers:** 65 px in closes with a soft background, 40 px elsewhere (decisions 94), since 41 px wasn't enough once.
- **The rings (brief, undercurrent motifs) were modelled nowhere.** They go into the animatic's dressing: a plain signet on every lead's left little finger, a thin band on the Follow's right ring finger until S6.2, then a paler band of skin. Which hand and finger are the agent's choice, the joined hands', so both can be seen together; the brief doesn't say.
- **For the human at M7, not now:** whether route (b) is worth it on a close like S4.2 if its hands must stay the render's. It adds skin light, cloth and the hall there.

## 146. 2026-12-01 — Rig round 42's gate: the arm's path taken; five fixes before the class; the sugar push's lost seat joins it; she doesn't make room for his lean (agent, from production log 129; for M5)

Decisions 94, 143, 144. Production log 129.
- **Taken:** the path of his arm (under hers, round her waist). Not installed.
- **Before the class:** his hand's turn in one way with the fingers level; the release slower and higher; her hand not through his arm as it arrives and leaves; his thumb along the index wherever it is over 5 mm in her ribs' skin.
- **The rule:** his hand at most 5 mm in her skin at all times; in her loose shirt only within 6 cm of her back. His forearm in her arm and ribs, sleeve on sleeve, is left and recorded per whip.
- **Her wrist:** no lift for the lean. Lifting it only in the whips where he leans would have her adjusting to him (human interventions 35), though the difference test can't see it. First a turn of his own elbow during the lean; up to 2 cm of hers only if that leaves over 8 mm.
- **The sugar push's compression** loses the seat for 5 to 10 frames (S4.2; also verse 1, verse 2 and the rest of chorus 1): item F. **Corrects 131 and 140's "seated":** `seat_check.py` read S4.2 on the song's frames and one hand pair. A shot on the tape (S4.1 to S4.3) is checked on the dance's frames from here.
- **The class, D and the clones** are then solved in scratch without another gate. The crowd waits for a table of its five worst whips and a cost.

## 147. 2026-12-01 — Tucks are led with upright hands; flat hands stay only for the tall-lead couples (human interventions 48; agent's reading; for M5)

- **Measured on the installed class** (`scratch/m5_review/tuck/tuck_hand.py`, 31 tucks, counts 2.0 to 5.25): the hands are flat from 2.25 to the end of the turn in all of them. His palm's plane lies 75 to 81 degrees from upright (median), his fingers rise 2 to 19 degrees; hers much the same.
- **The change:** from the hands meeting (about 2) to the start of her turn (about 3.5), both hands upright, palm to palm, fingers up (60 to 80 degrees above level), palms within 20 degrees of upright, his facing her; relaxed, a little short of a high five. As the hands go over her head they tip to the flat pivot, and come back. The cue's timing, her turn, the hands' readability a count early and the 1 m/s limit stay.
- **Height difference:** couples with 20 cm or more between their ears keep the flat hands: lead1's (20 to 24 cm; five of 31 class tucks, among them the main couple's at 156). Everyone else gets the upright hands, the main couple's other tucks included. The crowd and the clones the same, by their own heights. The threshold is mine.
- **Also seen, for the rig agent:** at 156 (lead1 and the Follow) her palm and his are 57 degrees apart and 7.9 cm between centres at 3 to 3.5: not palm to palm, as the check `palms facing` reads 0.54 against 0.95 to 1.0 elsewhere. The other tucks are within a few centimetres.
- **Asked of the human:** whether the hands stay upright through the turn, or tip over as they go above her head (my default). Not blocking. **Answered (human interventions 49): they tip.**
- **Round 42's class solve waits for the tuck gate** (two tucks: the Follow's at 48 in verse 1 and at 60 in rotation 1, S3.2), so it is solved, installed and re-rendered once.
- **The video prompts:** the tuck's wording becomes "as he leads the tuck their palms meet upright, almost a high five, fingers up; no interlacing, nobody grips"; in the turn "her hand turning under his, palm to palm". (Supersedes "their palms meet flat above her head" in the route (b) wording.)

## 148. 2026-12-01 — The open low hold doesn't connect; it is posed again as a still, the human chooses, then the rig follows (human interventions 50; for M5)

- **Corrects 112, 129, 131, 140 and 146 (item F):** the agent called the open hold touching on the nearest bone distance (12.5 mm). On the skinned meshes at S4.2's dance frames (chorus 1, 1478 to 1510) and S3.2's (rotation 1, 1187 to 1211), less than 1 cm2 of her skin is within 5 mm of his, out of about 346 cm2 in her hand (none within 2 mm by triangles, which undercounts on these 1 cm quads); her knuckles are 7 to 8 cm above his index knuckle line; the palm centres are 11 cm apart, nearly all of it vertical; and her fingertips are above the cup's fingers, not inside it. `review/m5_connection_now.jpg`.
- **How it got through:** each check asked for the nearest point between two bones, and `seat_check.py` counted any touch. None asked how much skin was in contact, where the fingertips are, or whether the floor shows between the hands. The pictures showed it at S4.2's 4x, and the agent accepted them.
- **Next:** one hold is posed as a still (his left, her right), three candidates in two tensions, measured on the meshes (contact area, a see-through gap, fingertips inside, no penetration over 2 mm, a slip path so nobody is grabbed). `scratch/m3_dance/grip2/`, `renders/m5/grip2/`. The human picks; the rig then carries it as one fixed relative pose with stretch and compression variants, in place of the frame-by-frame fit.
- **Rig round 42** stops after the tuck gate: the class is not solved until the hold is chosen, so the class, D, the clones and the crowd are solved, installed and re-rendered once.
- **Not next:** more video generation, closer cameras, or hiding the gap. They repeat what Blender shows.
- **If the human sends photos of their own hands** (offered): looked at by eye to pose the hold, kept private with the other reference photos, never a model input, never on screen. They would be reference photos of a hand pose, not video of dancing, so the credits' claim (decisions 134, human interventions 47) stays true; the credits can say a photo was looked at for the pose.

## 149. 2026-12-01 — The rings are built and off until the hold is chosen; which hand, and which cameras, are decided then (agent, from production log 130; for M5)

Decisions 145, 148.
- **What reads:** on the left little finger (the agent's choice in 145) the signet reads in S4.2 and, as a dot, in S11.3; her thin ring never (about 1 px); the pale band in S6.2 only at 3160. On the right little finger it would read in S3.2 and a little in S6.4 and not in S4.2 or S11.3. No one hand reads in all five motif shots.
- **Waits:** the hold is being posed again (148), and the ring's finger and the angle of the hand follow from it. Then: the hand is chosen from the new hold; S2.1, S3.2 and S6.4 get a closer or brighter framing of the hands, since the motif is worth nothing unread; S10.6's ring goes in its generated hand.
- **Off:** `config/m5_rings.json` `enabled` false. No shot is re-rendered for them alone.

## 150. 2026-12-01 — Paused with rig round 42 at its second gate: the tuck's upright lead looks right, its contact doesn't, and the whip fixes are partly met (agent, from production log 131; for M5)

- **The tuck's pose** (upright, almost a high five, tipping over) reads as the human described, by eye. It isn't accepted: contact at counts 3.4 to 3.8 (0 to 2 cm2, 10 to 18 mm in), the kink in her elbow and the neighbour's arm.
- **On resuming, first:** the open hold is chosen (decisions 148), since the hold's contact and the tuck's are measured the same way and the fix may share a cause (her hand leaves its smooth target as her forearm swings; the agent suspects her in-plane wrist limits, not proved). Then G's counts 3.4 to 3.8 and its side effects, then A, B, E and the thumb, then the class once.
- **The agent's questions, answered by the agent for then:** contact must hold through counts 3.4 to 3.8 too (the hands stay joined while she turns), at a lower target than the lead (4 cm2, at most 3 mm in); the cloth-far miss is not accepted on the way in where the hand shows; the four solves run against the order are discarded (left in scratch, not used).
- **Standing:** nothing in the whole round is installed; HEAD's dance is the one the slices show.

## 151. 2026-12-01 — Three holds for the human to choose from, A recommended; the human's photos come first (agent, from production log 132; for M5)

Decisions 148.
- **The still works:** each candidate has 11 to 15 cm2 of skin contact (now under 1) and closes the gap. **Recommended: A** (fingers in to the middle joint, the same in stretch and compression); B is a lighter hook; C reads as a raised flat hand.
- **To settle with the human's photos, before the rig is built:**
  1. Her fingers cross his index before his middle and ring, because his index is above them when his hand is sideways. Is that how the hold sits, or do they go past it?
  2. Where his thumb rests: in A and B it stands well out from his hand, seen from above.
  3. His index and pinky "out a bit": in A and B his fingers read fairly flat.
- **What the rig would change:** steps 3, 6, 7, 8, 9, 10, 13 and 14 of `grip_hands` are replaced by a small table per couple, pair and tension (fitted once each in about 40 s, offline); the low hold's look-ahead passes go; his finger curl must use the finger's own axis.
- **Nothing is built until the human picks.** Paused (human interventions 51).

## 152. 2026-12-02 — The hold to build, from the human's photos: on the middle finger as taught, the index for variety; thumb up; fingers mostly flat (human interventions 54; for M5)

Decisions 148, 151.
- **Two holds, both real:** M (her fingers on his middle finger, his index beside her pinky, not under her hand) for the main couple and most couples; I (on his index, close to candidate A) for some couples of the class and the crowd, chosen by the agent and listed in the config. Neither by skill.
- **His thumb** points up, clear of her hand by at least 1 cm everywhere (no accidental grab); **his fingers** mostly flat, the index out to let her rest on the middle (in M).
- **Tension and compression** as in the photos: compression with her hand further in and the wrists closer.
- **First the stills** (the same moments as the last sheet, both tensions, M and I), for the human to compare with their photos; then the rig, as decisions 151 planned. Nothing else resumes until the human says so.

## 153. 2026-12-02 — M or I for the main couple: the human compares the stills with their photos; I is closest by eye (agent, from production log 133; for M5)

Decisions 151, 152.
- **For the human:** M (on his middle finger, as taught) or I (on his index) for the main couple and most couples. I reads closest to the photos on the agent's eye; M on this hand model shows his straight index past her wrist from S4.2's camera, like pointing. If M, a little more curl in his index would hide it, and the agent tries that before the rig.
- **Variety:** whichever the main couple has, the other goes to some couples (the agent proposes lead1, who doesn't fit M, and lead5 in the class; about one lead in four in the crowd).
- **The see-through rule** excludes the open V under an upright thumb (the human's photos show it).
- **Waits on the human.** Nothing else resumed.

## 154. 2026-12-03 — M is the hold; it becomes I, his index under her hand, where M can't hold; never over (human interventions 55; for M5)

Decisions 152, 153.
- **M** for the main couple and most couples; **I** throughout for a few (lead1, whose hands don't fit M, lead5, and about one lead in four in the crowd).
- **M to I and back:** where M can't hold (her hand turning in his: the tuck's pivot, the underarm pass, a rotation's hand-off, a free spin's catch), his index moves under her hand and the hold is I for that move, eased in and out over a few frames, then M again.
- **Never over:** his index is never on the back of her hand or across her fingers' backs. A check, frame by frame: his index's segments stay on her palm's side of her hand (or beside it, not above it), every couple, every joined frame.
- **Never sandwiched** (human interventions 56): no part of her hand between two parts of his from opposite sides, by any of his fingers, thumb or palm. The check, every couple and joined frame: wherever her hand's skin is within 3 mm of his, his touching surfaces may not face each other across her (normals more than 120 degrees apart within 4 cm), and a way up and out for her fingers stays open (the mouth-width test of production log 132). It replaces the agent's narrower "held between two fingers within 21 mm" test.
- **M's look:** his index a little more curled, so it lies beside her hand instead of pointing past her wrist from S4.2's camera (the agent's note in 153).
- **Next, on the human's go:** the rig carries M and I as per-couple tables (decisions 151), the switch and the never-over check, then the tucks (150), the whip's fixes (146, 150), and the class, D, the clones and the crowd solved, installed and re-rendered once.

## 155. 2026-12-03 — Rig round 42, stage 3 at the gate: the table-driven hold works in the rig, but its M breaks never-over; the human sees the next gate (agent, from production log 134; for M5)

Decisions 148, 154.
- **Taken:**
  - The rig places the low hold from a table (`table_hold`, after the arms plan and `wrist_last`, by weight). The hands touch: 9 cm2 of skin within 1 mm in S4.2, against under 1 before.
  - The lean, the whip's arms, the wings and the tuck at 60 are untouched.
- **Not taken:**
  - The table it used (rig_table2's M, lead2's on every couple) lays his index over her hand through nearly all of S4.2 and sandwiches her hand.
  - Where the hold forms and lets go in S3.2 his index lies along her wrist (index over 1.7 to 7 cm2), which reads as a grab.
  - lead1 is 11 mm deep on lead2's table.
- **Not sent to the human:** clips that break human interventions 55 and 56.
- **Next:**
  1. Rerun the same gate on rig_table3: per couple, M2 with the index curled (passes the sandwich, never-over and way-out tests on all ten stills), I fixed (round 2's I sandwiches her little finger's tip).
  2. Form and let go with her fingers arriving on his offered hand, checked at every weight.
  3. Keep the wrists within their limits and bring fingertip speeds back to the reference's.
  4. Then the human sees S4.2 and S3.2 moving.

## 156. 2026-12-03 — The hold's tables: M is round 3's (index curled), every couple on its own; the switch from M to I waits on the human (agent, from production log 135; for M5)

Decisions 154, 155.
- **Taken:**
  - Round 3's M (his index curled, lying beside her hand) is the M in `scratch/m3_dance/grip2/rig_table3.json`. It passes never-sandwiched, never-over and the way out on all ten stills.
  - Every pairing has its own polished entries, in both pairs and both tensions: lead2's pose on other hands went 2.6 to 6 mm deep and was sandwiched in 5 of 6.
  - `scripts/m5/sandwich.py` and `contact.py` are standing checks on every solve.
- **The crevice is a sandwich:** one of her fingertips held between two of his fingers fails. It is held there from both sides (human interventions 56).
- **Contact short:** an entry with 5.5 to 8 cm2 of her skin within 1 mm of his is danced as M if every other check passes. The 5.5 floor is the agent's, kept for now. Under 5.5, or with another check failing, the pair dances I, and 13 crowd entries fail outright. Four crowd couples have no table, because no bake has their figures.
- **The switch from M to I is not solved.** Moving his index from beside her hand to under it either goes 12 to 14 mm through her fingers or loses touch for a quarter to a third of the switch. The agent's way forward makes it her move (her fingers roll from his middle onto his index), and the human is asked whether her hand stays in touch.
- **Meanwhile the rig reruns the gate** (decisions 155) on the tables, M only:
  - the hold forms with her fingers arriving on his offered hand;
  - no switch;
  - where a move in the windows needs one, the frames are reported.

## 157. 2026-12-03 — Rig round 42, stage 3b: the hold in S4.2 is taken as the hold; S3.2's short hold into the tuck waits on the switch (agent, from production log 136; for M5)

Decisions 155, 156.
- **Taken:**
  - Every couple dances its own entries in `rig_table3.json`, M only, no switch.
  - S4.2 passes never-sandwiched and never-over in every joined frame (checked again by the agent), with 8.4 to 9.0 cm2 of skin within 1 mm.
  - Its clip goes to the human.
- **Not yet:**
  - S3.2's hold forms and goes into the tuck within about 30 frames. It is sandwiched or has his index on her back in 13 frames.
  - The human's answer on the switch decides the way in (her fingers rolling onto his index, a lift, or his index round her fingertips).
- **Still to fix before the class solve:**
  - S4.2's see-through at its end (1.01 to 1.25 cm against 1);
  - the wrists, up to 4.5 degrees past their limits in S4.2;
  - lead5 on I, 27 degrees past (his arm has to move);
  - the mirrored pair's dip at 1444 to 1448;
  - lead6 and follow1's M-to-I blend across the tension, unmeasured.
- **Nothing installed.**

## 158. 2026-12-03 — Close together, the hold angles down; the switch from M to I is built from that angle (human interventions 57; for M5)

Decisions 154, 156, 157.
- **The angle:**
  - As the partners come close (the compression and S3.2's short hold into the tuck), the joined hands drop and angle down. Their forearms slope into the hands, about 20 to 30 degrees below level at the closest (the agent's reading of "somewhat").
  - The angle eases with the partners' distance.
  - Her hand comes onto his from above, her fingers still on his middle and ring (M).
  - S4.2's compression changes with it: the clip the human saw is level.
- **The switch:**
  - From that angled hold, his index slides under her hand while her hand stays in touch. Then I for the move (her hand turning in his), and back to M after.
  - Checked at every key and half way between keys, with the same tests as before: never sandwiched, his index never over, nothing more than 2 mm through, at least 1 cm2 touching.
- **Who builds it:**
  - The hold agent builds the angled compression entries and the switch's keys per pairing, as `rig_table4.json`, offline.
  - The rig agent, in parallel, builds the angle with closeness into the rig. It also fixes the wrists (moving the arm where the wrist would pass its limit, lead5 first), S4.2's see-through at its end and the mirrored pair's dip at 1444 to 1448, and lays the switch's plumbing.
  - Then S3.2 is solved with the switch, and the human sees S4.2 and S3.2 again.

## 159. 2026-12-03 — Rig round 42, stage 3c: the hands lowered, not angled, until the angled poses come; no wrist goes past its limit for the angle (agent, from production log 137; for M5)

Decisions 157, 158.
- **Taken:**
  - As the partners close, the joined hands drop (6 to 8 cm at S4.2's compression), and both wrists stay within what they did in 3b.
  - S4.2 still passes never-sandwiched and never-over in every joined frame, on both pairs (checked again by the agent).
  - S4.2's see-through at its end is under 1 cm: the joined hands roll 10 degrees about his fingers' line as the partners close.
  - The mirrored pair settles in two stages (her hand down with her fingers open, then her fingers curled), which took away its sandwich at 1440 to 1449.
  - lead6 and follow1's right-hand pair is I throughout, in place of the blend across the tension.
  - The switch's marks are taken from the plan (tuck starts, underarm passes, side-pass pivots, free-spin catches). The underarm passes' marks start near count 0.5, not 1.5 (proposal 299).
- **Not taken:**
  - The stronger angle (his forearm 24 degrees down). It angles his side only, her forearm still rises into the hands, and her wrist goes further past its limit. The angle the human asked for (decisions 158) comes from rig_table4's angled compression poses, where both forearms slope (proposal 298).
- **Still to fix:**
  - lead6 and follow1's I while letting go (verse3, 4099 to 4102): sandwiched, his index on her back, her hand 7.7 mm into his. The agent's report left it out.
  - lead5's wrists on I (up to 22.7 degrees past) and lead4/follow6's and lead3/follow5's (13.4 and 12.9).
  - lead6 and follow1's M short of contact (5.8 to 7.6 cm2, above the 5.5 floor).
- **Not sent to the human:** S4.2 doesn't show the angle yet. They see S4.2 and S3.2 together once the angled poses and the switch are in.
- **Nothing installed.**

## 160. 2026-12-03 — The hold's round 4: at the closest, her hand lies over his index, and the switch to I is his index rising into her fingers; rig_table4 is the rig's source (agent, from production log 138; for M5)

Decisions 156, 158, 159.
- **Taken:**
  - The angled compression from `rig_table4.json` (`compress_down`). Both forearms slope down into the hands, her line about -30 degrees in his hand's frame. Placed on lead2 and follow3, his forearm is 24 to 27 degrees below level and hers 18 to 22.
  - At the angle, M is her hand over his index: her finger pads on his middle and ring, his index under her palm, his thumb up and clear. Round 3's M (index curled beside her hand) turned down didn't hold at any angle tried (her fingertips came round past his ring finger).
  - The switch is his index rising into her fingers while her fingers close onto it, about 10 keys in his hand's frame. It passes never-sandwiched, never-over, 2 mm and 1 cm2 at every key and half-way pose (the agent's check), and at every key (mine). Back to M is the same keys in reverse. 6 to 10 frames at 30 fps keeps the fingertips under 0.5 m/s against each other.
- **Open with the human:** whether her hand over his index at the closest still reads as their hold. Sent as a still, not blocking. If it doesn't, the switch has to be built again from another M.
- **Still to do:**
  - the crowd;
  - lead5's I ends, lead4/follow4 and lead3/follow4's main pairs;
  - the contact-short entries (14 of 34 angled M, 5 to 8 cm2);
  - keys from the level M to the angled M, so the hold changes cleanly as the partners close.
- **The rig takes it next:**
  - the angle eased with distance through those keys;
  - the switch at the marks;
  - S3.2 solved with the switch;
  - S4.2 and S3.2 to the human moving.
- **Nothing installed.**

## 161. 2026-12-03 — Rig round 42, stages 3d and 3e: the level hold of 3d is the base; the angle waits for the keys between level and angled; S3.2 forms in I; the tuck's palms are next (agent, from production log 139; for M5)

Decisions 159, 160.
- **Taken:**
  - 3d's level hold (S3L), with lead6/follow1's release as the forming reversed (her fingers open, then her hand lifts). It passes sandwiched and over through to the separation.
  - The underarm passes' marks from count 0.5 (proposal 299).
  - S3.2 forms straight into I. The partners are at arm's length there (0.83 to 0.91 m), so the angle and the switch from M are not available. Human interventions 55 allows I for a move where her hand turns. The same rule puts lead5/follow6 (an I lead anyway) and lead3/follow4 on I in chorus1.
- **Not taken yet:**
  - 3e's angle (S3P). It passes at the closest and reads as angled down at S4.2's framing. But the straight blend between the level hold and the angled one is sandwiched or over in 56 of S4.2's lead2/follow3 frames (both pairs), and in lead6/follow1's switch in verse3, his index stands up between her fingers before the angle comes in.
  - The angle goes in along the hold agent's level-to-angled keys (rig_table5), and the switch plays only where the hold is angled or along a level chain (proposal 300).
- **S4.2's "close" and S3.2's:** human interventions 57 is read as S4.2's compression, not S3.2's short hold, which is not close in the dance. This corrects human interventions 57's "Read as" for S3.2. Its reading for the compression stands.
- **Before S3.2 can pass:**
  - the tuck's upright palms (item G) put her hand 14 to 24 mm into his;
  - the hand-off from I into them (proposal 301): the rig fixes the palms, and the hold agent builds keys from I to them.
- **Found and listed for the class solve** (not new):
  - the mirrored pair forming through his hand in chorus1 at 1427 to 1436;
  - lead1/follow3 forming through at 4162 to 4171;
  - a right-to-right hold at the side pass (4164 to 4171) that no table covers;
  - the way-out fails in the whip at 203 and ease-outs.
- **Nothing installed. Nothing sent to the human.**

## 162. 2026-12-03 — M closes in with his index sliding under her palm; a brief overlap is allowed there only, out of every shot camera's sight (human interventions 58; agent, from production log 140; for M5)

Decisions 158, 160, 161.
- **The human's choice:** in M, as the partners close and the hands angle down, his index slides under her palm (beside her hand at stretch, under it at the closest, as in their two photos).
- **On the rigid models:**
  - That step may overlap: the edge of her palm, or her palm, against his index, for at most 2 to 3 frames.
  - Never sandwiched and never over still hold through it; his index may not touch the back of her hand.
  - Every other pose keeps the 2 mm limit.
- **Shown nowhere:** in each shot where a couple closes in M, the rig agent renders the slide-under frames from the shot's camera, and I look at them. If the overlap shows, that shot's couple closes in I instead (level I to angled I passes, round 5), or the camera's cut is moved. Each case is logged.
- **Round 5 taken:**
  - the replaced angled entries (70 of 84 pass every check; the rest are short of contact area, or I's fingertip checks);
  - the I down_chains;
  - the re-run switches.
- **The hold agent's round 6:**
  - the slide-under made as small and short as it can be, with the overlap's place and direction recorded per chain;
  - the near misses;
  - the tuck's upright palms and the keys from I into them;
  - then the crowd.
- **Nothing installed.**

## 163. 2026-12-03 — Rig round 42, stage 3f: the tuck's palms and pivot get their own per-couple entries and chain; the human isn't asked to choose between a gap and an overlap (agent, from production log 141; for M5)

Decisions 147, 150, 161.
- **Taken into the rig's base (S3GI):**
  - Through an upright tuck, the table keeps her hand on his. In the palms and the pivot it is never sandwiched and never over.
  - The tuck's elbow pole applies only in upright tucks: the neighbour's arm is fixed.
  - The kink at counts 3.5 to 3.9 is fixed.
- **Not met:**
  - In the palms, the hands barely touch (under 1 cm2 within 1 mm, target 4).
  - In the pivot, his hand goes up to 17.8 mm into hers.
  - The hand-off from the low hold into the palms is sandwiched or over in 7 to 9 frames per tuck.
  - lead5/follow6's palms don't meet at all.
- **The fix** (the agent's proposal 303), from the hold agent:
  - per-couple entries for the upright palms (4 cm2 within 1 mm, at most 3 mm in, his thumb clear);
  - keys from the low hold into them;
  - a chain for the pivot, her hand turning on his and going under it above her head while keeping touch.
- **Not asked of the human** (the agent's proposal 304): a choice between the gap and the overlap. Both fail the hold's own rules, and the entries above are the way to meet them.
- **Nothing installed.**

## 164. 2026-12-03 — The hold's round 6: palms and I chains taken; the slide-under, the pivot and the hand-off go round again in stages; a brief loss of touch is allowed in transitions (agent, from production log 142; for M5)

Decisions 162, 163.
- **Taken into the table** (rig_table6):
  - the 18 I down_chains;
  - lead5/follow5's angled I and lead3/follow5's switch;
  - upright palms for lead2/follow3, lead3/follow3 and lead5/follow6 (palm to palm, 4.0 to 5.0 cm2, her hand offset 2 to 2.5 cm toward his little finger);
  - a right-to-right hold for lead6 and follow1's side pass in verse3 (an open handshake: palm to palm, both thumbs up, no grip; the agent's reading, checked against the shot when the rig plays it).
- **Not yet:**
  - The slide-under. Most chains still sandwich her hand or put his index on her back on the way, and the human's never-sandwiched and never-over have no exception.
  - The pivot.
  - The hand-off from the low hold into the palms.
- **The next try, in stages:**
  - **The slide-under:** her palm rises and rolls to the angled height while her finger pads stay on his middle and ring; then his index alone moves in under her palm, ducking at its knuckle; then her palm settles on it. The overlap allowed by decisions 162 is only her palm against his index, in the middle stage.
  - **The pivot:** from a turned-round end posed as its own entry, with her hand lifting 2 to 3 mm as her fingertips pass his.
- **My own criterion relaxed for transitions only:** the 1 cm2 of touch may drop for up to 3 consecutive poses of a chain, if the gap between the skins stays under 5 mm (it reads as joined at every shot's framing). The human's rules (never sandwiched, never over, nobody grabs) don't relax.
- **Nothing installed.**

## 165. 2026-12-03 — The hold's round 7: the main couple's slide-under taken, with her palm over his index tip for three poses of the slide (decisions 162 as written); the pivot taken for two couples; a pose whose skins touch counts as joined in transitions (agent, from production log 143; for M5)

Decisions 162, 164.
- **Where the overlap may fall:**
  - Decisions 162 allows her palm, or its edge, against his index in the step where his index goes under her palm.
  - Round 7 shows that on these meshes the step can't be split into a rise with no overlap and then an index move with it (decisions 164's staging): her palm passes over his index as it rises.
  - So the overlap may fall anywhere in the slide (round 7's stages A and B). It is still only her palm against his index, at most 3 poses in a row on the meshes, and at most 2 to 3 frames once the rig places it, out of every shot camera's sight.
  - Never sandwiched, never over and her way out stay absolute everywhere.
- **Touch in transitions** (my own rule; decisions 164 amended):
  - A pose whose skins touch counts as joined even when the touch is under 1 cm2.
  - Up to 3 poses in a row may part, as long as the gap stays under 5 mm.
  - Holds keep 1 cm2. The tuck's palms keep 4 cm2 at counts 3.4 to 3.8 (decisions 150).
- **Taken into the table** (from rig_table7):
  - **The slide-under chains:** lead2/follow3 main (S4.2's main pair), lead0/follow0 other and lead0/follow2 other.
    - lead2/follow3 main's half-way into stage C, at 2.03 mm, is taken as at the limit.
    - Its stage B keys don't move (his index is already under her palm), so the rig drops them rather than pausing the hands.
  - **The turned-round ends** for lead2/follow3, lead3/follow3 and lead5/follow6.
  - **The pivot chains** for lead2/follow3 and lead5/follow6.
    - lead2/follow3's half-way at 3.4 mm, between keys 22 and 23, is taken provisionally.
    - The rig's per-frame bake must show 2 mm or less at the frames it plays there; otherwise a key goes in.
- **Not taken:**
  - **The other 15 rebuilt M chains:** 40 poses sandwiched, over or with no way out. Most come from a 50 degree duck of his index, which the agent's grid picked without first rejecting variants that break an absolute rule.
  - **lead3/follow3's pivot.**
  - **The hand-off into the palms,** which is not solved.
- **Until its slide-under passes,** a couple holds level at the closest (the rig's base, S3GI), as now. No couple goes on screen with a failing chain.
- **Hold round 8:**
  1. lead2/follow3 other's one failing pose, so S4.2's two pairs can go to the rig together;
  2. the remaining 31 M chains under the rule above, rejecting any variant that breaks an absolute rule before comparing overlaps;
  3. lead3/follow3's pivot, and one key in lead2/follow3's;
  4. the hand-off with waypoints (her fingers off his index, out past his fingertips, then onto his palm);
  5. then the crowd.
- **Nothing installed.**

## 166. 2026-12-03 — Rig round 42, stage 3g: S3GP is the rig's base; the hover before the settle is cut to 3 frames; the dance's own contacts come under the human's rules too; S4.2 with the angle and the slide-under next (agent, from production log 144; for M5)

Decisions 163, 165.
- **S3GP is the base** in place of S3GI. The hold now forms with her hand lifting off his first, his hand turning into the hold as she clears, and her hand kept off his until the settle. Re-formings start unformed, and the low hold forms again by the table after the tuck's palms part. My check of all 34 bakes agrees with the agent's gate frame for frame: 29 failing pair-frames in all. On the pairs S3GI's gate covered (chorus1's lead5/follow6, rotation1 and verse1), that is 20 against S3GI's 50.
- **Not yet:**
  - **rotation1 1308:** his index over the back of her fingers (0.67 cm2, 0.0 mm) as S3.2's hold re-forms. The human's never over has no exception.
  - **The hover:** her hand held at full weight but apart from his for 7 frames (S3.2), 14 (verse3) and 2 (chorus1) before the settle brings her down. Cut it to at most 3 frames apart (decisions 165), with the settle starting as she arrives over his hand.
  - **The tuck's hand-offs into the palms:** chorus1 1494 to 1497, rotation1 1217 to 1219, verse1 973 to 980. These wait on the hold agent's chain_I_to_palms.
  - **The dance's own contacts, where no hold is formed:**
    - verse1 946, 958 and 1028;
    - rotation1 1182;
    - verse3 4162 to 4164 (her little fingertip 19.5 mm into his palm), 4129 to 4142 (12.9 mm), 4230, and the way out at 4085 to 4165.
    - Never sandwiched, never over and nobody grabs hold whether or not the table holds the hands. Where two hands touch without a hold, they are kept apart or given a proper hold.
  - **Verse3's right-to-right pair** (4164 to 4171) gets rig_table6's right-to-right entry.
  - **Wrists:** 683 frames past against S3GI's 620, the worst in the tuck's upright palms. These come back with the hand-offs.
- **Stage 3h, in this order:**
  1. **S4.2 with the angle** easing in and out (20 to 30 degrees at the closest, decisions 158 and 161), the two pairs playing the taken slide-under chains (rig_table7 with the hold agent's round 8 re-measures). Render the slide frames from S4.2's camera and check them by eye (decisions 162), and make half-speed and 1x MP4s for the human.
  2. 1308 and the hover.
  3. The taken pivots for lead2/follow3 (S3.2) and lead5/follow6 (chorus1's tuck), and the right-to-right entry.
  4. The dance's own contacts.
- **Nothing installed.**

## 167. 2026-12-03 — The hold's round 8: rig_table8's slide-under chains and pivots taken; the hand-off into the tuck's palms goes to the human (agent, from production log 145; for M5)

Decisions 165, 166.
- **Every in-between is now measured at the plain midpoint of its keys,** which is what the rig plays. Round 7's stage A halves were measured on a raised path instead.
- **Taken into the table** (rig_table8):
  - **32 of the 34 M down_chains with the slide-under,** every couple on screen first among them: S4.2 and S3.2's lead2/follow3, verse 1's lead3/follow3 and verse 3's lead6/follow1, both pairs each.
    - Three poses measure 2.01 to 2.10 mm by my measure (lead0/follow2 main, lead3/follow4 other). They are taken as at the limit; the rig's per-frame bake has the last word.
    - Stage B moves in every chain (his index turns 10 to 25 degrees), so the rig keeps B's keys.
  - **The three pivots:**
    - lead2/follow3 with one key added;
    - lead5/follow6 as it was;
    - lead3/follow3 rebuilt from a turned-round end with her thumb posed, where her thumb flicks out briefly at the key added at 15.5. That is checked from the shot camera when the rig plays it.
- **Not taken:**
  - **lead2/follow4 main:** a fourth palm-on-index pose in a row, against the 3 decisions 165 allows.
  - **lead6/follow6 other:** its start, round 3's level M entry, has been sandwiched since round 3. That entry is re-posed in round 9.
- **The hand-off from the low hold into the tuck's palms is not solved.**
  - On rigid hands there is no path from her fingers on his index to palm to palm that keeps touch without her palm crossing his fingers. Every crossing found so far sandwiches her hand.
  - Whether her hand stays in touch through it or comes off his for a moment is a question about the dance, so I am asking the human.
  - My own transition rule (decisions 165) waits on that answer for this move.
- **Hold round 9:**
  1. lead6/follow6 other's level M entry;
  2. lead2/follow4 main;
  3. the crowd;
  4. the hand-off for lead2/follow3, lead3/follow3 and lead5/follow6 once the human answers.
- **Nothing installed.**

## 168. 2026-12-03 — The hand-off into the tuck's palms: her hand comes off his for a moment and meets his palm to palm (human interventions 59; for M5)

Decisions 147, 167.
- **The human's answer:** in a tuck, her fingers leave his index, and her hand meets his palm to palm, fingers up, like a high five.
  - The hands are apart for about a quarter second at most, and a couple of centimetres at most.
  - Nothing grips.
- **The hand-off's own rules:**
  - Never sandwiched, never over and a way out still hold through it.
  - My transition touch rule (decisions 165) gives way for this move only: the hands may part for up to about a quarter second at the shot's frame rate (the hold agent counts it in poses once the rig's timing is known), with the gap at most about 2 cm.
  - The palms' own contact at counts 3.4 to 3.8 (decisions 150) is unchanged.
- **Her arm has to reach it.** Round 42's stage 3h found that the hold agent's pivot poses, played in the rig, bend her wrist 129 to 152 degrees, and sandwich her hand on the way. The hand-off is built with her forearm as the dance carries it, so the rig can play it without breaking her wrist.
- **Next:** the hold agent builds the hand-off for lead2/follow3, lead3/follow3 and lead5/follow6, ahead of the crowd.

## 169. 2026-12-03 — Rig round 42, stage 3h: H3P is the rig's base, with S4.2's angle and slide-under; the pivots wait for poses her arm can reach; the keep-off covers the heel of his hand (agent, from production log 146; for M5)

Decisions 162, 166, 168.
- **S4.2 passes with the angle and the slide-under on both hands,** checked by me on every frame:
  - nothing sandwiched or over, and a way out throughout;
  - her palm over his index tip on 2 frames each way (main hand, up to 3.4 mm) or 1 (other hand, 2.2 mm);
  - the overlap hidden under her palm at the shot's framing.
  - The clips went to the human (the H3J set, after the H3G set it replaces).
- **The base is H3L, re-solved as H3P** (the hold agent's chains moved to `m8/*_final`; H3P = H3L to 0.0 cm in chorus1).
  - It is S3GP with S4.2's chains played (the slide in 5 frames at the closest, her hand's and fingers' rates tripled while a chain plays), and the 1308 fix (the settle waits until she is over his hand).
  - Its gate fails on 28 pair-frames, against S3GP's 29.
- **Open:**
  - **The hover:** 10 to 13 frames apart before the settle; the target stays at most 3.
  - **verse1 923 to 924:** 2.3 and 5.4 mm, from the 1308 fix.
  - **S4.2's wrists:** hers up to 26.4 degrees past the rig's limits, his 15.5.
  - **The dance's own contacts.**
- **verse3 4162 to 4164 is a real 19 mm penetration** (her little fingertip in the heel of his hand), not a fault of contact.py. The keep-off is extended to his palm's heel and his wrist, for held and unheld hands alike.
- **The pivots are not played until they are re-posed within her wrist's reach** (stage 3i's forearm file; decisions 168). Played as built, they bend her wrist 129 to 152 degrees and sandwich.
- **The right-to-right entry** needs a new pair kind in the table's code.
- **Nothing installed.**

## 170. 2026-12-03 — Rig round 42, stage 3i: in the tucks her arm follows her hand, and the hands tip over above her head before she turns; the turn becomes a swivel by her own turn; H4I is the next base (agent, from production log 147; for M5)

Decisions 147, 150, 163, 168, 169; human interventions 48 and 49.
- **Her arm follows her hand.** From count 1.4 to 5.6 of each upright tuck, her elbow and forearm are solved to her hand, within 75 and 90 degrees of the dance's own and at up to 240 and 360 degrees a second, with her arm kept off bodies. Before this, the rig kept her forearm as the dance had it and her wrist absorbed the difference.
- **The palms are the hold agent's per-couple entry** (rig_table8's tuck_palms), not stage 3f's construction. Decisions 150's test at counts 3.4 to 3.8 passes on every frame of all three tucks.
- **The tip-over comes earlier,** at counts 3.0 to 3.5 instead of 3.4 to 4.7. The human's description is upright in the lead, tipping over as the hands go above her head. His palm faces down through her turn, with the entry held in his hand's frame through the tip.
- **The turn is a swivel by her own turn.**
  - Her hand turns on his palm about the contact's normal by as much as her forearm turns: about 270 degrees by count 5, 330 to 420 by 5.5 to 6.
  - The 180-degree turned-round end (decisions 165, 167) is no longer the target.
  - The hold agent builds the swivel as a chain keyed by turn angle, every 15 degrees, with the range of forearm slants that keep her wrist in reach. The rig plays it by her forearm's turn. Until then the rig's rigid stand-in plays, and loses touch from about 60 degrees.
- **H4I is the base for the next stage,** not installed. It has to lose, before anything is installed:
  - 73 new elbow and wrist snaps across the class, up to 7.4 cm a frame a frame;
  - her upper arm into her head (up to 4.6 cm);
  - the new sandwiches at chorus1 1513 to 1514, verse1 1048 and verse3 4228.
  - The other couples' upright tucks, moved by up to 52 cm, get checked too.
- **Still open from earlier stages:**
  - the hover;
  - verse1 923 to 924;
  - verse3 4164;
  - the dance's own contacts at verse1 958 and 1028 and rotation1 1182;
  - the right-to-right pair (no link in the dance there: kept apart);
  - S4.2's wrists.

## 171. 2026-12-03 — The hold's round 9: every slide-under chain passes; the hand-off and the swivel go round again; the crowd's angled I entries taken (agent, from production log 148; for M5)

Decisions 167, 168, 170.
- **All 34 M down_chains now pass** (rig_table9): lead6/follow6 other on a re-posed level M (round 3's was sandwiched), and lead2/follow4 main with one key added.
- **The crowd's angled I entries:**
  - 92 of 94 are taken, all within the human's rules by my check. 27 of them miss round 3's finger-shape checks (tips in the cup, pads on his inner fingers, the underside) or 8 cm2 of contact; they are taken as round 5's angled entries were (decisions 162), since the crowd is seen small.
  - lead_E08b/follow_E08b other and lead_W00b/follow_W00b other are sandwiched and go round again.
  - The crowd's angled M entries and its chains are still to come.
  - Four crowd pairings (lead_E05b, W02b, W11b, W12b) have a figure with no hand mesh, so they can't be posed. They are noted here, to be framed so their hands don't read, or given hands, when the crowd is placed.
- **Not yet:**
  - **The hand-off as a high five** (human interventions 59): built for the three tuck couples. It still has his index on her back as she lands (lead2/follow3), absolute failures round the lift (lead5/follow6), and 3.3 to 5.5 mm and half a frame too long apart (lead3/follow3).
  - **The swivel** (decisions 170): built every 15 degrees with its reach ranges. Her fingers cross his thumb and wrist at about 150 to 255 and 315 to 345 degrees, parting up to 6.3 mm or going 12 to 16 mm in.
- **For the swivel's crossings,** in this order:
  1. her fingers bent back at those angles;
  2. the swivel's centre moved toward his fingers;
  3. her hand slid along his palm;
  4. last, a brief lift within decisions 165's transition rule.
- **Nothing installed.**

## 172. 2026-12-04 — Rig round 42, stage 3j: JL is the base; her arm through her head and the other couples' tucks go on the list; every played frame is checked, not only the chain's own poses (agent, from production log 149; for M5)

Decisions 168, 170, 171.
- **JL is the base,** not installed. It is H4I plus:
  - the tip eased over counts 2.8 to 3.6;
  - the tuck's elbow swing eased;
  - body avoidance;
  - the keep-apart fading out instead of stopping;
  - lifts into the palms entry and out at the parting;
  - S3.2's first high-five hand-off.
  - Snaps are down from 76 to 52 against H3L; the rest are listed.
- **A chain is now checked where the rig plays it.**
  - The rig's frames fall at arbitrary points along a chain, and a frame between two passing in-betweens can still go through (S3.2's hand-off, 12.5 mm at 1221).
  - From now on the hold agent checks every chain at steps of 0.01 along it, as well as at its keys and in-betweens.
  - The rig writes a per-frame table for every chain it plays (frame, place on the chain, contact, wrist, her hand's step), and the hold agent adds keys where a frame fails.
- **The hand-off's turn moves out of the air:** her hand turns while still touching (rolling on his fingers before the lift, and on his palm after the landing), so the 7 frames apart hold little turn (human interventions 59). Her forearm leads the turn by about 3 frames.
- **Her arm through her head in the turn** (13 to 31.5 mm on the skins) has to go. The first levers to try:
  - the joined hands higher above her head through the turn, with his shoulder in range;
  - the slant the swivel chain allows.
- **The other couples' upright tucks** use the dance's own grip in the hand-off and palms, sandwiched and up to 23 mm through, as before the tip-over. Every couple that tucks upright gets its own palms entry, hand-off and swivel; the rig lists them for the hold agent.
- **Open:**
  - rotation1 1311 to 1313: over, new in JL;
  - chorus1's 8 frames apart into the palms;
  - verse1 1048 to 1049 and verse3 4228;
  - the hover, verse1 923 to 924, verse3 4164;
  - the dance's own contacts at verse1 958 and 1028 and rotation1 1182;
  - S4.2's wrists.

## 173. 2026-12-04 — The tuck's own limits: up to 3 mm deep from the hand-off through the parting, and small gaps in the swivel; the human's rules unchanged (agent, from production log 150; for M5)

Decisions 150, 165, 168, 170 to 172.
- **Depth:** through an upright tuck, from the hand-off into the palms to the parting, nothing may go past 3 mm. That is decisions 150's limit for the palms, now for the whole tuck. The hands are above her head and moving, and the swivel's in-betweens sit at 2 to 3 mm wherever her fingers cross his.
- **Apart in the swivel:** her hand may come off his palm by up to 8 mm for up to 6 frames at a time, as it swings past his thumb. Above her head, at every shot's framing, that still reads as the hands joined. The hand-off keeps its own rule (human interventions 59: up to 7 frames, up to 2 cm).
- **The human's rules are absolute in the tuck as everywhere:** never sandwiched (a fingertip or her thumb in the crevice between two of his fingers counts), never over, a way out, nobody grabs.
- **The shot check:** each tuck's frames are looked at from its shot camera before anything goes to the human, as with the slide-under (decisions 162).
- **Round 10 taken:** 44 of the crowd's 45 new entries.
- **Not yet:** the swivels and hand-offs.
  - On lead2/follow3 they come down to her thumb: between his ring and little fingertips at 135 and 172.5 degrees in the swivel, and its tip in his palm at the hand-off's landing.
  - The roll-first hand-off isn't pursued.

## 174. 2026-12-04 — Rig round 42, stage 3k: KG is the base; S3.2's hold re-forms in I after the tuck; S3.2 goes to the human once the re-form passes (agent, from production log 151; for M5)

Decisions 161, 170, 172, 173; human interventions 55.
- **KG is the base,** not installed. It is JL with:
  - her arm's swing back after the tuck not eased;
  - her head tilting up to 12 degrees away from her raised arm through the turn, so her arm passes over her head, not through it;
  - the entry's lift at 7 mm;
  - the hold agent's swivel played in S3.2.
- **S3.2's tuck passes under decisions 173,** from the hand-off through the swivel. Her wrist stays inside the palms limits through the turn.
- **S3.2's hold re-forms in I after the tuck,** as it formed in I before it (decisions 161).
  - Re-forming in M puts his index over her fingers as they come down (1310 to 1313).
  - Easing her arm's swing differently doesn't clear that without bringing back elbow snaps of up to 10 cm.
  - The human's rule for where M can't hold is his index under, in I (human interventions 55).
  - The hover before the settle (11 frames there) is cut at the same time.
- **The head tilt is kept** if it reads as a dancer ducking under her own arm from S3.2's camera. If it reads as more than that, 8 degrees is the fallback (S3.2's arm then 9.5 mm into her head).
- **When the re-form passes,** S3.2 through the tuck is rendered from its shot camera at half and full speed, checked by eye, and sent to the human.
- **Open:**
  - her forearm into his at 1252 (29.6 mm, before the turn);
  - her wrist as they part (up to 22 degrees past);
  - 61 snaps;
  - the other two tuck couples' chains;
  - verse1 1026 and 1048 to 1049, and verse3 4228;
  - the dance's own contacts.

## 175. 2026-12-04 — The hold's round 11: palms entries for every class tuck, nine swivels and the main couple's hand-off taken (agent, from production log 152; for M5)

Decisions 173, 174.
- **Taken into the table** (rig_table11):
  - **Palms entries** for the 8 class tuck pairings that had none. The class's 11 pairings now all have one.
  - **Swivels** for lead2/follow3, lead5/follow6, lead6/follow6, lead0/follow0, lead0/follow1, lead0/follow2, lead3/follow5, lead4/follow5 and lead5/follow0. All pass decisions 173 at every 0.01 of the turn.
  - **lead2/follow3's high-five hand-off** (human interventions 59), timed by her hand's travel and apart under 7 frames.
- **The rig plays them in the class's tucks** as they come, with the old hand-off where a new one hasn't passed. Each tuck's frames are checked from its shot camera before anything goes to the human.
- **Not yet:**
  - lead3/follow3's swivel past 180 degrees;
  - lead4/follow6's past 202.5, and its palms entry raised;
  - nine hand-offs;
  - the crowd's 67 upright tucks.
- **Hold round 12:**
  1. The hand-offs, class first, from lead2/follow3's recipe, with each apart stretch at most 7 frames at that tuck's own tempo.
  2. lead3/follow3's swivel from 180 degrees, built from a turned-round entry (round 8's), and lead4/follow6's.
  3. The crowd's upright tucks in batches: palms entries, then swivels, then hand-offs.

## 176. 2026-12-04 — Rig round 42, stage 3l: MI is the base; S3.2 goes to the human as work in progress; next, the dance's own brush at 1182 and the hand-off frame at 1222 (agent, from production log 153; for M5)

Decisions 174, 175.
- **MI is the base,** not installed. It is KG plus S3.2's hold re-forming in I after the tuck, and the hold agent's high-five hand-off (z2) with her forearm leading by 3 frames.
  - **The main hand never breaks the human's rules in S3.2's window.**
  - **The re-form:** no hover at full weight. As she comes over, her hand is apart for 5 frames while the table's weight ramps; that is taken, because every faster way over sandwiched her fingers or bent her wrist up to 55 degrees past.
- **S3.2 went to the human as work in progress,** so they can judge how the tuck reads, with its faults listed. Leaving 1182 off that list was my miss; it goes in the next note to the human.
- **Next, for the rig, in this order:**
  1. **rotation1 1182:** the dance's own brush of the other hands, his index on her back, inside S3.2's shot.
  2. **The hand-off at 1222:** his middle fingertip 16 mm into her palm in the rig, where the hold agent's chain is 0.8 mm clear. To be found by comparing the rig's two hands at that frame with the chain's pose.
  3. **Her forearm over his** as the hands go up (up to 3 cm at 1253): by moving where the palms meet, not by bending her wrist further.
  4. **Forearm files for every class tuck,** so the hold agent checks each couple's poses against that couple's own arm.
  5. **The other couples' chains** as they arrive. lead2/follow3's second upright tuck at chorus1's beat 84 gets its own gate window.

## 177. 2026-12-04 — Rig round 42, stage 3m: ML is the base; the hold agent's checks skin her hand with her forearm; chains are kept to the tuck they were made for (agent, from production log 154; for M5)

Decisions 175, 176.
- **ML is the base,** not installed.
  - S3.2's other pair is kept apart through S3.2's tuck: the dance's own brush at 1182 is gone, and S3.2 breaks none of the human's rules on either pair.
  - S3.2's own chains and re-form play at its tuck only (beat 60), not at the couple's second upright tuck (beat 84).
- **Her palm's skin moves with her forearm.** The heel of her palm is weighted partly to her forearm, so a wrist bent past its limit folds it onto his hand: 16 mm at S3.2's 1222, where the rigid-hand check read 0.8 mm clear.
  - From now on the hold agent checks every hand-off and swivel with her hand skinned from the rig's forearm, frame by frame (`out/forearm_class_tucks_ML.json`, all 19 class tucks).
  - It checks a couple's chain against every one of that couple's tucks.
  - A chain that can't pass at all of them gets a second chain, keyed by beat.
- **Open:**
  - **The free hands passing through each other** at S3.2's 1266 (18.5 mm, no link): in the clips the human has.
  - **Her forearm over his as the hands go up** (up to 3 cm). Removing it costs 15 to 17 degrees more wrist bend. Whether the overlap shows is checked from S3.2's camera before choosing.
  - **Beat 84's own chains.**
  - **The other class tucks' chains,** as they pass.
- **Not to the human yet:** the corrected S3.2 (1182 and 1222 fixed) goes once the hold agent's re-checked hand-off plays. The free hands at 1266 and the hand-off at 1222 are to be listed to the human with it.

## 178. 2026-12-04 — The hold's round 12: what plays while the hands hold is what must pass; the swivel may stand off a few millimetres; fix rounds check every pose they will be measured on (agent, from production log 155; for M5)

Decisions 173, 175, 177.
- **Taken** (rig_table12):
  - lead4/follow5's hand-off, checked with her palm's skin on her forearm against both of its tucks;
  - lead4/follow6's raised palms entry;
  - 8 of the crowd's palms entries.
- **The swivel past about 195 degrees plays while the hands part.** In the rig, her forearm turns about 180 degrees while the table holds (production log 154), and the rest plays as the table lets go.
  - So a swivel must pass decisions 173 to 195 degrees.
  - Past that, the parting's rules apply: never sandwiched, never over, a way out, nothing past 3 mm. Touch is no longer required.
- **The swivel may stand off by up to 6 mm for as long as it needs,** and by up to 8 mm for up to 6 frames (decisions 173). This is because her palm's heel, skinned with her bent wrist, lifts off his palm through part of the turn (lead5/follow6: 0.3 to 5.8 mm over 14 frames). Above her head, at every shot's framing, that reads as joined. The shot check confirms it per tuck.
- **The hold agent's fix rounds check every pose the final measure checks,** in-betweens close together included. Keys closer than 0.004 of the chain are merged, not added.
- **Next, hold round 13:**
  1. the fix rounds;
  2. lead2/follow3's hand-off at the lift-off, and its chain for beat 84;
  3. the class's other hand-offs;
  4. the other swivels re-read against `out/forearm_class_tucks_ML.json` to 195 degrees;
  5. the crowd's palms entries, then its swivels and hand-offs.

## 179. 2026-12-04 — Rig round 42, stage 3n: NI is the base; the table lets go of a tuck by her turn, not by the count; the dance's own hands are kept apart after a tuck lets go (agent, from production log 156; for M5)

Decisions 177, 178.
- **NI is the base,** not installed.
  - S3.2's free hands are kept apart through its turn (1252 to 1278). S3.2 breaks none of the human's rules on either pair, at a cost of three small snaps on her left arm.
  - The hold agent's swivels play in lead2/follow3's, lead5/follow6's and lead4's tucks, clean through the pivot and turned pose.
  - An entry with no pivot chain takes its turn axis from its swivel chain. Without one, lead4's tucks never turned her hand on his, and her arm went through her head; now it doesn't.
- **The table lets go of a tuck by her forearm's turn,** about 225 to 260 degrees, not by counts 5.2 to 5.6. Then the swivel's lift off his palm, which starts at 195 degrees, actually plays.
- **After a tuck lets go,** the dance's own hands are kept apart until they separate. They come back sandwiching her hand at 74, 84 and 192, and at lead4/follow5's re-forms. Nobody grabs, and the human's rules hold whether or not the table holds.
- **Checks sample finely enough for any frame the rig plays:**
  - swivels every 1 degree of turn;
  - hand-offs every 0.005 of the chain.
  - The rig's frames move whenever its timing changes, so probing them once isn't enough.

## 180. 2026-12-04 — The hold's round 13: four swivels taken; every hand-off follows one shape, unhook, turn clear, land (agent, from production log 157; for M5)

Decisions 168, 173, 178, 179; human interventions 59.
- **Taken** (rig_table13): the swivels of lead2/follow3, lead5/follow6, lead4/follow6 (with the lift off his palm past 195 degrees) and lead4/follow5. All pass decisions 178 with her palm skinned on her forearm, at every one of the couple's tucks.
- **Every hand-off follows one shape,** built from the hold the rig plays at its start (M or I):
  1. **Unhook, touching:** her fingers straighten and slide off his (off his middle and ring from M, off his index from I). Her hand moves off along her own palm's normal no faster than her fingers clear.
  2. **Turn clear:** her hand keeps a steady 1 to 1.5 cm from his skin while it turns to the palms' orientation, mostly about the palms' normal. At most 7 frames apart and 2 cm, as the human chose.
  3. **Land:** along his palm's normal onto the palms entry, over about 2 frames.
- **This replaces adding keys to the old paths,** which hasn't produced a passing hand-off out of M since round 10.
- **Sampling:** swivels every 1 degree and hand-offs every 0.005 of the chain (decisions 179), so a rig frame always falls within half a step of a checked pose.

## 181. 2026-12-04 — Rig round 42, stage 3o: OF is the base; after a tuck lets go, her hand heads for a place clear of his, never for the dance's own hand; a held palm-on-index overlap is a failure (agent, from production log 158; for M5)

Decisions 162, 165, 178, 179; human interventions 56, 58.
- **OF is the base,** not installed. It is NI with the table letting go of a tuck by her forearm's turn (225 to 260 degrees). All six partings with the lift now pass decisions 178.
- **Between letting go and the re-form, the table blends her hand toward a place clear of his:**
  - the re-form's own approach where a re-form follows;
  - otherwise the dance's own hand moved clear of his first.
  - Never toward the dance's own hand while it is inside his. Blending toward that target sandwiched her hand 15 to 22 mm at every tuck that lets go. A push applied after the blend works at half strength or less there.
  - The 18 snaps at the release are measured again with the new target.
- **S3.2 is re-rendered only when:**
  - its after-the-let-go frames (1294, 1301) are clean;
  - and lead2/follow3's new hand-off at 60 plays.
  - If the new target doesn't clear 1294 and 1301, 60 alone goes back to the release by count. Its parting passed that way.
- **A held palm-on-index overlap is a failure.**
  - Her palm over his index is allowed only inside the slide under, for at most 3 frames in a row, out of every camera's sight (decisions 162, 165).
  - The checks count any longer run as a failure, not as "palm on index".
  - 192's hold at 3840 to 3856 (11.7 to 13.2 mm for 17 frames, since 3n's ND at least, in S6.8a's first frames) is fixed in the next stage.
- **Every bake runs in a gate.** This stage's cut gate is accepted, because the windows it didn't bake equal 3n's to 0.000 cm. The next gate bakes every window.

## 182. 2026-12-04 — The hold's round 14: four hand-offs and six swivels taken; a hand-off turns the short way, with his rise, evenly in the world; every chain is read in the world; swivels go on a smooth curve keyed every degree (agent, from production log 159; for M5)

Decisions 173, 178 to 181; human interventions 59.
- **Taken** (rig_table14):
  - the hand-offs of lead2/follow3 at 60 and 84, lead0/follow0 and lead0/follow2;
  - the swivels of lead0/follow0, lead0/follow1, lead0/follow2, lead3/follow5, lead6/follow6 and lead5/follow0.
  - All pass the human's rules, decisions 173 and decisions 178 at every pose I re-checked.
- **A hand-off turns the short way,** the way his own rise turns.
  - **The angle:** her fingers' angle about his palm normal goes from the hold (150 to 170 degrees) through 90 to 0, never through 180.
  - **The apart stretch:** it sits on his rise, about frames 15 to 22 of the hand-off's 28.
  - **Her turn:** spread evenly across that stretch in the world, so she turns about 120 to 136 degrees there and he turns the rest.
  - **Why:** turned the other way, her hand had to turn about 300 degrees in under 5 frames.
- **Every chain is read in the world before it is sent.** Each pose goes on his hand from the rig's joints, frame by frame. The read gives:
  - her turn per frame;
  - the part of it about her forearm's line, against the rig's 24 degrees a frame;
  - her knuckle's step and second difference.
  A chain checked only in his hand's frame isn't finished.
- **A landing over kinks.py's 3 cm** counts as passing motion only after I've seen it in the rig's half-speed 4x clip.
- **The swivels' arm snaps come from the corners at their 15-degree keys,** which the rig plays linearly.
  - Each swivel goes on a smooth curve with a key every degree, and every key is checked.
  - The target is a corner of 0.25 mm a degree or less, using the smallest smoothing that passes every rule.
  - The taken swivels stay taken until their smooth versions pass.
- **Machine share:** while the rig gates, the hold agent runs at most 8 workers with torch's threads capped, and my re-checks at most 4.

## 183. 2026-12-04 — Rig round 42, stage 3p: the rebuilt hand-offs play with their own fingers; 3 mm is the touch limit for her palm on his index; no tuck stops while her arm is still returning; after the let-go she lifts off before she turns back (agent, from production log 160; for M5)

Decisions 173, 178, 181, 182; human interventions 59.
- **The base for stage 3q** is PG plus the rebuilt hand-offs (lead2/follow3 at 60 and 84, lead0/follow0 and lead3/follow3 at 48, lead0/follow2 at 171), not installed. PG itself isn't installable:
  - a 23 cm elbow snap at 48;
  - lead6/follow6's wrist 112 degrees past its limits;
  - 85 snaps against ND's 68.
- **Fingers in a chain move no faster than 2 cm a frame,** in each hand's own frame, at the rate the rig plays.
  - The rig plays a passing chain's fingers exactly: hand-offs now, swivels once their fingertip read passes.
  - Everywhere else its finger cap stays.
  - Every chain is read for this before it's sent, by the hold agent and by me.
- **Her palm or fingers resting on his index at 3 mm or less is the I hold's touch.** Decisions 181's failure is a run of more than 3 frames past 3 mm.
- **No tuck stops playing its hold while her arm's return is unfinished.**
- **After the let-go,** at full table weight, her hand first lifts straight off his palm along its normal to 3 cm. Only then does the table hand her back, with the keep-apart acting on the hand actually played.
- **A wrist far enough past its limits to read as an injury blocks installing,** whether or not a shot sees it. The partings get a wider and faster forearm twist.
- **Swivel smoothing** (replacing decisions 182's 0.25 mm): a corner times the rate the rig plays must stay under about 2.5 cm. That is a corner of at most 1.3 mm a degree to 195 degrees and 0.75 mm from 195 to 300.
- **S3.2 was sent to the human** as work in progress (PH), with what's still wrong:
  - no way out at 1183;
  - the hover at 1188 to 1202;
  - the wrist flick at 1221 to 1222 and the edge-on hand at 1223 to 1224;
  - 1275 at 3.1 mm;
  - the hands above the frame during the turn;
  - the shirt through her hair;
  - the parting by count.

## 184. 2026-12-04 — The hold's round 15: eight hand-offs taken with their fingers opening evenly; a swivel must be in her arm's reach from her shoulder; her crossing bends are spread in the chain, not smoothed away (agent, from production log 161; for M5)

Decisions 178, 182, 183; human interventions 59.
- **Taken** (rig_table15):
  - the hand-offs of lead2/follow3 at 60 and 84, lead0/follow0, lead0/follow2, lead3/follow3, lead4/follow5, lead6/follow6 at 28 and lead0/follow1;
  - lead6/follow6's smooth swivel (lam 3, a key every degree), which plays under the rig's finger cap until her fingertips read 2 cm a frame or less.
- **A swivel must be in her arm's reach.**
  - Each key is solved from her shoulder, using her arm's lengths and the rig's own frames (its reach file). Her wrist stays within the palms' limits; report against the gate's.
  - Swivels built only against a stale forearm put her wrist 140 to 148 degrees past its limits at 173 and 179. That reads as an injury.
  - **If a couple can't stay in reach and touching until 195 degrees,** the hold agent reports the angle where reach runs out. I'll decide whether that couple's lift starts earlier, an exception to decisions 178.
- **Her fingers' crossing bends are spread over more degrees in the chain,** keeping each crossing, so her fingertips move 2 cm a frame or less. Smoothing her finger angles over the chain breaks contact.
- **Machine share:** while another agent runs heavy work, my re-checks stay at 4 workers in all.

## 185. 2026-12-04 — The hold's round 16: her elbow is steered to keep her wrist in reach; a landing out of reach comes a frame later; a swivel lifts where her reach runs out (agent, from production log 162; for M5)

Decisions 178, 183, 184; human interventions 59.
- **Her elbow is steered** along the hold agent's per-tuck path while a hand-off plays (`arm_solve.elbow_path`, eased in over 6 frames). Then her wrist stays inside the palms' limits. Each path keeps her elbow's second difference under 3 cm, except where the palms' limits pin a frame, accepted up to about 3.2 cm (60's 1226).
- **A hand-off whose landing is out of her reach lands a frame later:** lift-off at u 0.571, last turn key at 0.786, touch at 0.821. That's still at most 7 frames apart.
- **A swivel touches to 195 degrees** (decisions 178) if, before 195, her wrist goes no more than 8 degrees past the palms' limits. That covers 60 and 84 (up to 7.5), lead3/follow5 at 209, lead5/follow0 at 185 and lead6/follow6 at 28.
- **Otherwise the lift starts where her wrist first passes the palms' limits,** never before 160 degrees: lead3/follow5 at 179 (173), lead5/follow0 at 173 and 179 (168), lead6/follow6 at 22 and 48 (178). From the lift the parting rules apply, and her hand turns into reach as it lifts.
- **A swivel's seat on his palm is a smooth function of her turn** (no jumps between keys), and its corners stay under decisions 183's targets.
- **Hand-offs are built from the hold the rig plays at that tuck now** (its current start-holds file), never an older one.

## 186. 2026-12-04 — Rig round 42, stage 3q: QF is the frozen next base; S3.2 isn't re-sent until her wrist is fixed at the parting; the project is paused by the human (agent, from production log 163; for M5)

Decisions 183 to 185; human interventions 59.
- **QF** (`scratch/m3_dance/r42/cfg/QF.json`, code `fz2_s3q_QF`, elbow paths `cfg/elbow_paths16_QF.json`) is the next base. It isn't installed or gated. It holds:
  - every hand-off that passed (fingers exact);
  - the elbow paths eased in;
  - the formed-hold rule;
  - the release turned toward neutral about her palm's middle at 360 degrees a second, after a 3 cm lift with the played hand kept apart;
  - 60 letting go by her turn.
- **QF needs a full gate before anything else builds on it.** The formed rule and the elbow paths touch every hold.
- **S3.2 isn't sent to the human again** until her wrist at the parting is inside the palms' limits in the shot's own frames. The human keeps PH's S3.2 (production log 160).
- **The human paused the project** at about 17:10 to save usage, after the hold-shots animatic. On resuming, in this order:
  1. re-check QZ's gate bakes myself;
  2. gate QF;
  3. the hold agent smooths the reach swivels as s6084w and re-measures them (s6084w first). Results of the measures left running are in `scratch/m3_dance/grip2/m16/`;
  4. the later-landing hand-offs (b137, b173, lead3/follow5, b185, lead4/follow6);
  5. the rig bakes the swivels and the release at 84;
  6. then S3.2's re-render for the human.

## 187. 2026-12-04 — His palm faces forward through the tuck; the palm-down tip-over and the swivels built on it are withdrawn (agent, from human interventions 60; for M5)

Decisions 147, 170, 178, 184, 185, 186; human interventions 48, 49, 59, 60.
- **Withdrawn:**
  - decisions 170's tip-over: his palm facing down through her turn, the contact within 30 degrees of vertical by count 3.5;
  - the swivel by her own turn about that contact's normal;
  - every swivel chain built on it (rounds 9 to 16);
  - their reach rebuilds and the lift angles of decisions 178 and 185.
  - The wrist far past its limits at the partings (decisions 184, 186) came from this pose: her hand palm up under his while she turns.
- **His palm faces forward through the tuck,** fingers up, as in the lead. It turns down only for a follower significantly shorter than her lead, and only slightly.
  - How much, and from what height difference, I'll propose from the cast's heights and show the human as stills before building.
- **What stays:**
  - the hand-off into the upright palms entry (human interventions 59; decisions 180, 182, 183);
  - the elbow paths for the hand-offs;
  - the fingertip rule;
  - solving her arm from her shoulder;
  - the release lifting off before it turns back.
- **Open for the human when work resumes:** with his palm facing forward, how her hand stays with his while she turns under. Options to show:
  - her palm turning on his;
  - her fingers pivoting round his;
  - her hand coming off briefly as in the hand-off.
- **The resume order of decisions 186 changes.** First come stills of the tuck's turn with his palm forward, for the human, and the question above. Then the rig drops the tip-over and the hold agent rebuilds the turn. QF's gate and the parting's wrist are judged after that.

## 188. 2026-12-04 — The tuck's turn is her fingers pivoting around his, his palm forward; work resumes for the tuck fix only (agent, from human interventions 61; for M5)

Decisions 183 to 187; human interventions 48, 56, 59, 60, 61.
- **The turn:**
  - The hand-off lands palm to palm, his fingers up (as built).
  - From about count 3.0 her hand rises along his palm until her fingers lie loosely over his fingertips, her palm on top.
  - Through her turn, her fingers pivot around his fingers, about the line they point along, by her own turn. His hand keeps facing forward. Her hand turns with her body, so her forearm doesn't have to twist through the turn.
  - She lets go by lifting her fingers up off his, then the rig hands her back as before: lift first, played hand kept apart, turned toward neutral.
- **The rules:**
  - Nobody grabs: her fingers loose, his fingers together, his thumb clear.
  - Her fingertips never between two of his fingers.
  - Contact at 3 mm or less, stand-off as decisions 178 set it, her arm in reach from her shoulder.
  - Fingertips at 2 cm a frame or less, and corners within decisions 183's targets.
- **The slight downward turn for a much shorter follower** (human interventions 60). My default, to be shown in the first animatic and changed if the human says so: none while she is within 12 cm of his height; past that, 1 degree per extra centimetre, at most 15 degrees.
- **Scope:** only the tuck fix (palm forward, the finger pivot, its release). Animatics of the hold shots go to the human as each step plays, S3.2 first. The other open items wait.

## 189. 2026-12-04 — The hold's round 17: the tuck's turn is a drape, her fingers hooked over his fingertips and turning with her; the main couple's passes to 183 degrees; the parting is open (agent, from production log 164; for M5)

Decisions 185, 187, 188; human interventions 56, 60, 61.
- **The pivot is a drape:**
  - her hand near-upright beside his fingertips (held at 75 degrees from on top);
  - her fingers nearly straight, with the knuckle joints bent so they hook loosely over his fingertip ends;
  - her hand turning about his fingers' line with her own turn, lagging it by 30 degrees where reach asks.
  - A hand on top of his fingertips is out of her reach.
- **The rise from the palms to the hook is its own chain,** played by count from 3.0 to her turn's start.
- **Taken** (rig_table17): lead2/follow3's drape (pivot_ds and its rise, with the measured exports swivel_mds and swivel_mdsr) and its elbow paths, valid to turn 183 at 60 and 84.
- **The parting after 183 is open.**
  - For the human's animatic, the table lets go at 183, with a small lift toward her, the keep-apart and the turn toward neutral.
  - Next to try: her fingers open off his fingertip ends (which works), then her hand stops turning and is carried over his fingertips toward her side.
- **The class's drapes are rebuilt at a fixed 75** once the parting is decided.

## 190. 2026-12-04 — The tuck is driven by his push on her outward-turned hand; the drape is withdrawn; the tuck fix is paused (agent, from human interventions 62; for M5)

Decisions 187 to 189; human interventions 48, 56, 59, 60, 61, 62.
- **Withdrawn:**
  - the drape (decisions 189), her fingers hooked over his fingertips with her hand turning about his fingers' line, and its exit back round them (round 18's chain ed, rig QG8);
  - the rig's turn key by her forearm's angle about his fingers' line, which runs 10 to 15 frames ahead of her body and winds back at four tucks.
- **The tuck, as the human describes it:** her hand turns clockwise until her fingers point outward. He then pushes her palm with his, palm forward (human interventions 60), and that push is the torque that turns her. Nobody grabs; never sandwiched.
- **Kept:**
  - the hand-off into the upright palms (human interventions 59);
  - his upright palm and the slight downward turn for much shorter followers;
  - her arm solved from her shoulder, and the elbow paths;
  - the fingertip rule;
  - the release lifting off before it turns back;
  - the body-yaw turn measure (her shoulders' yaw), which is the better key for her turn.
- **On resuming, in order:**
  1. A still sheet of the hand's clockwise turn to point outward, from her view and from behind her hand, at two amounts, plus his push. The human confirms the direction, the amount and where "outward" points before anything is built.
  2. Then the hold agent builds it from her shoulder, keyed by her body's turn.
  3. Then the rig plays the push. This may need his arm to drive her turn, which is new to the rig.
- **Paused** at about 21:30 at the human's request. Nothing is to run until they pick it back up.

## 191. 2026-12-08 — The tuck's hand turn is 45 degrees clockwise as she sees it, then his push turns her (agent, from human interventions 64; for M5)

Decisions 187, 190; human interventions 60, 62, 64.
- **The tuck, settled:**
  1. The hand-off lands palm to palm, his fingers up.
  2. Her hand turns about 45 degrees clockwise as she sees it. Her fingers tilt out toward her right, and her palm stays on his. (Column 2 of `renders/m5/grip2/round19/tuck_hand_turn_still.jpg`.)
  3. He pushes her palm. The push turns her to her right (clockwise from above), and the hands stay palm to palm through the turn.
- **Not yet settled, to ask or show when work resumes:**
  - how the hands part at the end of her turn;
  - whether her hand keeps its 45 degrees through the turn or turns further with her;
  - where his push comes from in his arm.
- **When work resumes:**
  - the hold agent builds the 45-degree turn from the palms entry, read from her shoulder (reach_QG0, keyed by her body's turn), with the rules as before;
  - the rig plays his push as his arm's own motion, which may need new rig work.
- **The pause continues:** nothing runs until the human picks the tuck fix back up.

## 192. 2026-12-08 — The tuck stays palm to palm into an inverted hold; her hand's further turn comes from reach alone; his push is his body's step; the let-go is withdrawn except before a free spin (agent, from human interventions 65; for M5)

Decisions 183, 185, 190, 191; human interventions 59, 60, 62, 64, 65.
- **The tuck, whole:**
  1. The hand-off lands palm to palm, his fingers up.
  2. Her hand turns about 45 degrees clockwise as she sees it, its palm on his.
  3. His body steps forward on 4, and his hand, held in his arm's frame, presses her palm. She turns to her right.
  4. Through her turn her palm stays on his. Her hand turns further on his palm, by whatever angle keeps her wrist best in reach from her shoulder, smoothly. It's measured by her body's turn, not her forearm's.
  5. She ends facing him in an inverted hold.
  6. During the next move that hold is undone, by her hand turning back on his or by a brief release (at most 7 frames, as human interventions 59 allows). That comes after the tuck itself plays.
- **Withdrawn:**
  - the let-go at the end of the tuck (release by turn, lift, keep-apart, turn toward neutral) and the re-form into the low hold, except for tucks that end in a free spin;
  - decisions 185's lift angles.
- **His arm** holds the raise it has, with his hand upright. No push is added to his arm.
- **Order:**
  1. The main couple's tucks at 60 and 84: the hold agent's chain, the rig plays it, and an animatic goes to the human.
  2. The inverted hold's exit in the next move.
  3. The class.

## 193. 2026-12-08 — The tuck's chains keyed by her body's turn; a free spin parts, a step back keeps the hold with his arm reaching; the inverted hold's exit is a brief release; every chain is read for her whole hand's turn per frame (agent, from production logs 168 to 169; for M5)

Human interventions 59, 62, 64, 65; decisions 183, 191, 192.
- **Every tuck chain is keyed by her body's turn** (her shoulders' yaw from her counter-turn's low point, turn_body_deg), not her forearm's angle.
- **The palm chain:**
  - her hand holds 45 degrees clockwise on his palm while she turns;
  - it turns on to about 135 as she comes round to face him, along the path her reach chooses;
  - she ends in the inverted hold.
- **His push:**
  - his raise ends by count 3.5;
  - his hand holds its place in his chest's frame through counts 3.5 to 4.5, then eases back to his own arm over 4.5 to 5.0;
  - his turn into the next hold is eased at 10 degrees a frame at most.
- **At beat 48** (applying human interventions 65's rule):
  - lead0/follow0's turn runs on into a spin, so the hands part where her tuck turn ends;
  - lead3/follow3 and lead6/follow6 stop turning and step back, so the hands stay joined and his arm reaches out with her (to 93% of its length).
- **The inverted hold's exit:** turning back on his palm is out of her reach, so it's a brief release.
  - Her hand leaves his for at most 12 frames, travels clear of his fingers, and hooks into the next move's hold: I before the left side pass after 60, M before the sugar push after 84.
  - Human interventions 59's 7 frames and 2 cm were for the hand-off. The human is told the exit's length.
  - The rig lets the next hold settle late enough for the hook to take 8 to 9 frames.
- **Every chain is read for her whole hand's turn and her palm's step per played frame,** relative to his hand and in the world. Over about 25 degrees or 3 cm a frame fails, as does any fingertip over 2 cm a frame in its own hand's frame.
- **Accepted:** lead6/follow6 at 22 and 28 end 2.7 and 5.9 degrees past the palms' limits, inside the 8-degree allowance.

## 194. 2026-12-08 — Her elbow goes out through the turn (agent, from human interventions 66; for M5)

Decisions 185, 193; human interventions 65, 66.
- **Through her turn** (the palm chain, from her turn's start to the inverted hold), her elbow sits on the OUTWARD side of the line from her shoulder to her wrist: away from her body, toward her right, as far out as her wrist's limits allow. The hand's path stays as it is.
- **Measured** as her elbow's offset from that line along her torso's sideways axis (positive is out), each frame. It's reported with every turn's elbow path, beside her wrist against the palms' limits and her elbow's world second difference.
- **If out-and-in-reach can't both hold at a frame,** the hand's angle on his palm may shift a few degrees to make room, and the change is reported. Out wins over the gate's tighter limits, never over the palms'.
- **The hand-offs and exits** keep their elbow paths for now. Whether her elbow should go out there too is for the human to say when they see the turn.

## 195. 2026-12-08 — Her hand's path on his palm is chosen with her elbow out (agent, from human interventions 67; for M5)

Decisions 191, 192, 194; human interventions 64-67.
- **Her hand's turn on his palm** through the tuck (psi, keyed by her body's turn) is chosen again. The reach cost gains a term for her elbow out: the most-out elbow inside the palms' limits at each pose, from elbowprobe21.
- **The entry stays:** palms, her hand turned about 45 degrees clockwise as she sees it, before his push (human interventions 64).
- **Where her elbow can't be out at the approved angle,** her hand turns further, by 20-60 degrees. This happens at counts 3.9-4.8, at the turn's end, and in the inverted hold, which goes to about 175 degrees in place of 135.
- **Her hand's turn** stays smooth and one way where the dance allows. Within 6 frames at 4.5-4.8 the needed direction flips, and the build reports how it handles that.
- **Limits:**
  - her whole hand within 25 degrees a frame relative to his, her palm within 3 cm a frame;
  - fingertips within 2 cm a frame;
  - contact (3 mm or less, never sandwiched) at every pose, checked by a new contact table and measure;
  - her wrist inside the palms' limits;
  - her elbow's world second difference under about 3.5 cm.
- **The exits and hand-offs** are re-fitted to the new inverted-hold angle where they meet it.
- **Main couple first,** then shown to the human from in front and from the side, then the class.

## 196. 2026-12-08 — The agent's calls through the rig's stage 3s and the hold's round 21: the 48 reach, the exit's release, the hand-off's air turn, her forearm steered, two hand paths for the human (agent; for M5)

Production log 170; human interventions 59, 65-67; decisions 193-195.
- **At 48:**
  - lead6/follow6: his arm follows her at reach 0.57.
  - lead3/follow3: reach 0.55, his hand 5 cm higher, and a lead-only lean of up to 7 degrees (decisions 94).
  - lead0/follow0 ends in a free spin, so the hands part at her turn of 395-403, then release.
- **The inverted hold's exit:** her hand is off his for up to 12 frames (about 0.4 s), and her palm steps up to about 3.7 cm a frame in the air.
  - His hand holds its place until she lets go (count 7.85, or 7.5 at 60 for B and C2), and then turns to the next hold.
  - The human was told the exit lets go briefly.
- **The hand-off's air turn:** every hand-off turned her whole hand about 40 degrees a frame.
  - The human's rule (human interventions 59: at most 7 frames and 2 cm apart) is kept.
  - My own read's limit is relaxed for the air frames only: 32 degrees and 4.2 cm a frame, against 25 and 3. That makes room for a 60-degree touching roll in the unhook and a landing 15 degrees short of the entry.
  - The human is to see it, with a 9-frame version offered if it still reads fast.
- **The hand-off elbow paths** (21w) are taken for now. The class's elbow-out turn paths are taken, decisions 194's option (a).
- **Her forearm:**
  - Where a path steers her elbow, the rig also steers her forearm to the path's frame. It follows at up to 20 degrees a frame, within ±140.
  - Elsewhere, a soft cost keeps her hand from rolling on her forearm.
  - A hard rule for that failed: the turn needs more roll than a forearm has.
- **The turn's paths** play by her body's turn up to her turn's peak, then by frame. Her turn's small reversal at the end no longer runs the path backward.
- **Decisions 195 found no hand path within the palms' limits and contact that keeps her elbow out through the whole turn.** Two go to the human:
  - B: her hand turns further clockwise, as asked, to 157.5 in the hold.
  - C2: her hand turns back counterclockwise early, then on to the same hold. Its elbow is out for the most frames, with a quick swing in just before the hold.
  - Both raise his hand about 15 cm and move it about 10 cm toward her right from count 5.65, through the hold. That gets her elbow out in the hold.
- **Nothing goes to the human until it plays clean in the rig's bakes.** B and C2 are held for a 9-10 mm palm press in the rig's play.

## 197. 2026-12-08 — A counterclockwise hand turn is tested before anything is built on it (agent, from human interventions 68; for M5)

Decisions 191, 195, 196; human interventions 64, 67, 68.
- **The human's tentative note** (counterclockwise "after all") is tested before anything is rebuilt.
- **"Counterclockwise"** is read in human interventions 64's frame: as she sees her own hand, her fingers tilting to her LEFT (inward), the mirror of round 19's column 3.
- **Built in the hold's round 22:**
  1. **A probe:** the most-out elbow within the palms' limits, per stretch of the tuck (the rise, counts 3.9-4.35, 4.35-4.8, 4.8-5.3, 5.3-5.7, the hold), for her hand turned from -210 to +60 degrees about his palm's normal (+ is clockwise as she sees it). The contact table is extended to the counterclockwise angles.
  2. **A still sheet** for the human: the entry turned 45 degrees counterclockwise, beside the 45 clockwise they chose, from her view and from behind, with her elbow drawn.
  3. **If the probe shows her elbow out for more of the turn than C2:** a counterclockwise chain (entry, turn and hold), elbow-out paths and exits, measured and re-checked, played by the rig, and shown beside C2.
- **His push stays his step on 4** (human interventions 65). Whether a counterclockwise hand still reads as his push turning her goes to the human with the still.
- **B2 and C2 are kept** (QH7yB2, QH7yC2). Nothing is withdrawn until the human chooses.

## 198. 2026-12-08 — Joint-viability checks for shoulder, elbow and forearm; her tuck turn re-made as a response to his push (agent, from human interventions 69; for M5)

Decisions 192-197; human interventions 65, 69.

**1. Joint viability, per frame, both dancers' arms** (a new check beside contact, the wrist's palms' limits and the whole-hand read):
- **Shoulder** (humerus against the chest, the thoraco-humeral angles, ISB Y-X-Y):
  - elevation, plane of elevation (0 = out to the side, 90 = forward, past 90 = across the body, below 0 = behind), axial rotation (internal/external);
  - the rotation limits depend on elevation.
- **Elbow:** flexion 0 to about 145-150, with no hyperextension past about 5 (her) / 0 (him).
- **Forearm:** pronation and supination from neutral (thumb up with the elbow bent), about 80 each.
- **The wrist:** as now, the palms' limits (40/65/20/25) for comfort.
- **Two tiers for each:**
  - **natural:** what a dancer does under a partner's light load, about 80% of normal active range. Excess is reported, not failed.
  - **injury:** past normal active range (AAOS-style normal values), or a loaded combination that injures (high elevation with full internal rotation; full external rotation with the arm out and back; the arm forced behind the back while raised). Any frame there fails.
- **Applied to every candidate the agents build and every bake the rig reads,** and re-read on what the human has seen (B2, C3, D5).

**2. Her body's turn in the tuck** (main couple first, 60, then 84, then the class), re-made from the dance's own animation into a response to his push:
- **Start:** her turn starts from his push on 4. Before it there's no turn of her own (the counter-turn's settle only).
- **Led by her arm:** her hand goes where the push sends it, then her shoulders follow her arm, and her hips her shoulders. Her hand traces its path over or beside her head, and her body turns under it.
- **Speed:** her turn picks up through the push, is carried by momentum after, and settles into the anchor. It comes from a simple model (his push's torque about her axis, then momentum and friction), not from the dance's own curve.
- **Pivot:** she turns on her own vertical axis under the joined hands. Her centre stays over her support foot, and her footwork is re-placed to suit.
- **First:** a diagnostic of the dance as it is, at 60: his step and push, her hand, her shoulders' and hips' yaw, and her centre's path, on one timeline. Then the model's version beside it, as a still and a timeline for the human, before anything is re-animated.

**3. The hand path** (D or C2) is re-fitted to the new turn. D is the working basis meanwhile, because it best keeps her elbow out (human interventions 66, 68). The human chooses when the turn is right.

## 199. 2026-12-08 — Her tuck turn from his push, as modelled: the main couple at 60, then 84 (agent, from human interventions 70; for M5)

Decisions 198; production log 175 (the rig's stage 3u).
- **Her turn in `pat_TUCK`, for the main couple only (by b0):** made by the stage 3u model in place of the time-keyed trapezoid.
  - The torque is his step's forward velocity through his held frame, at her hand's lever from her left pivot ball.
  - Rate: w' = k·tau − 0.4·w − friction, with the anchor's brake from 5.5.
  - Fitted so she turns the dance's 390 degrees and rests at about 5.85: gain and friction 22,207 and 70 at 60; 48,630 and 60 at 84.
  - Her hips follow her shoulders 0.12 count behind, and her chest's unwind is timed into the push.
- **Her footwork:**
  - 3: R steps in to the pivot place.
  - 4: the L ball plants under where the hands will be, her centre over it, and she spins on it to about 5.0.
  - 5: R is a step back into the anchor's place, not a second pivot.
  - &5 L, 6 R: the anchor in place.
  - Her travel is held from 4 to 5, and the foot solver's pivot is checked so her planted ball spins in place.
- **Checks on the re-animated dance before any hands:**
  - her centre over her ball through the spin (within about 3 cm);
  - the ball planted with no slide;
  - her hips and shoulders lag in order;
  - her turn starting with his step;
  - the joint check (decisions 198) on both bodies.
- **The hands are then re-fitted on the new rows:** D's chain (keyed by her turn), its rise, hold-on and lift by count, and the hand-off, turn and exit paths. Each passes the joint check, contact, and the whole-hand read per frame.
- **Shown to the human** (front view and side views) at 60 before 84 is done the same way. The class tucks keep the keyed turn unless the human asks.

## 200. 2026-12-09 — Her hand rotates gradually counterclockwise through her turn, from the entry to the inverted hold (agent, from human interventions 72; for M5)

Decisions 195-199; human interventions 68, 72.
- **Her hand's angle on his palm** (psi, + clockwise as she sees it) turns counterclockwise continuously through her turn: from D's entry (about -45 at count 3.75) to the inverted hold.
  - The hold is about -210 (+150's orientation, the angle the joint check allows in the hold), or wherever the joint check settles, reached counterclockwise. No hold-then-unwind, no clockwise reversal.
  - Its rate is spread over the turn: about 4-7 degrees a frame, shaped by the joint check, contact and her elbow.
- **The search space is widened:**
  - the contact table about his palm's middle (and the other pivots) extended counterclockwise past -180 to about -240;
  - the slides kept;
  - the seat-and-elbow search allowed every resting seat on the way, with a gradual, monotone counterclockwise prior in place of the one-way-from-a-held-entry path.
- **Kept:**
  - the joint check is a hard constraint (no injury frames);
  - contact (never sandwiched or over, 3 mm or less);
  - the whole-hand limits;
  - her elbow out where the joint check allows (human interventions 66).
- **The safe arm (QH8b) and forced-out arm (QH8bOut) are both set aside.** The new path is rendered front-on beside QH8b for the human.
- **Unchanged and carried on beside it:**
  - the hand-off (the joint check opens no palm seat before count 2.6; next try: the hands joined in the unhook to about 2.4, landing 2.6);
  - the exit by rotating (next try: his hand keeps turning through the air);
  - the re-animated dance (QH8a6).

## 201. 2026-12-09 — Overhead her hand swivels around his upright fingers, then settles palm to palm into the inverted hold (agent, from human interventions 73; for M5)

Decisions 198-200; human interventions 60, 61, 65, 72, 73.

**The tuck's grip, in three parts, keyed by her body's turn and the count:**
1. **The entry and the start of her turn:** palm to palm, her hand rotating gradually counterclockwise against his from about -45 (decisions 200).
2. **Overhead** (the joined hands within about 15 cm of her vertical axis, roughly counts 4.0-5.6 at 60): her hand swivels around his upright fingers about the vertical, as she spins.
   - His fingers are the pin, his palm forward and fingers up.
   - Her fingers wrap or cup his fingers. Her palm turns off his as she swivels and back onto it after.
   - The swivel takes up her spin, so her arm no longer winds up.
3. **As she comes round** (about 5.6-6.2): her hand settles palm to palm into the inverted hold, at the angle the joint check allows.

**The search space gains a swivel family:**
- her hand around his fingers' axis at every 7.5-15 degrees of swivel, all the way round;
- her fingers in the shapes from round 25 (flatter to curled, the fingers'-line pivot), and her palm's offset from his fingers;
- each state measured for contact, then joint-checked.
- The transitions palm to swivel and swivel to palm are states too.

**Rules kept:**
- his index never over her hand's back;
- never sandwiched (her finger between two of his, or his between two of hers);
- 3 mm deep at most, touching throughout (the hands don't part);
- the whole-hand and fingertip limits;
- the joint check hard (no injury frames);
- her elbow out where it allows.

**The drape withdrawn in human interventions 62** (her fingers hooked over his fingertips with his hand tipped) isn't brought back. Here his fingers stay upright, and her hand turns around them.

**The finished hand is measured, then played by the rig on the re-animated dance (QH8a6) and rendered front-on, from the side and wide** for the human.

## 202. 2026-12-09 — The tuck's hold solved from a realistic shoulder and a connected-hands constraint, the hold falling out of the solution; her elbow not in (agent, from human interventions 74; for M5)

Decisions 199-201; human interventions 60, 65, 66, 69, 71-74.

**Confirmed:** her hand's direction into the inverted hold as in QH8c3 is right. Seen from behind the back of her hand, it's clockwise, through her fingers across his. Decisions 200's "counterclockwise as she sees it" is withdrawn as a prescription.

**The faults:**
- Her whole arm rotates well ahead of her body's turn.
- Her elbow comes in across her front (4.35-5.3 at 60). Not acceptable.

**The method changes.** The hold is no longer chosen from a table of hand-on-hand seats along a prescribed path (the counterclockwise turn of decisions 200, the swivel of decisions 201). Instead, one continuous solve per frame over the tuck (at 60 first) gives her arm (shoulder to hand) and her hand's pose on his together, under:
1. **A realistic shoulder.** Beyond the joint check's ranges (`scripts/m5/joints.py`), how a shoulder actually moves:
   - her arm's motion tied to her torso: it doesn't lead her body's turn. The lead is measured on QH8c3, and QH8b, to set the limit;
   - the coupling of elevation, plane and axial rotation, and the shoulder girdle when the arm is overhead;
   - angular rates at the shoulder.
   Taken from published shoulder kinematics, with sources, as joints.py's limits were.
2. **The hands connected in some form:** her hand touching his anywhere workable (palm, fingers wrapping, fingertips), measured continuously, not from fixed seats. The human's rules stay:
   - never sandwiched;
   - his index never over her hand's back;
   - 3 mm deep at most;
   - touching throughout;
   - the whole-hand and fingertip limits.
3. **The joint check hard** (no injury frames).
4. **Her elbow not in across her front.** Out where the joints allow (human interventions 66), and never across.

**His hand** stays as played (palm forward, fingers up, human interventions 60), with the small turn about his forearm the joints need. His push still drives her turn (decisions 199). The rig's dance (QH8a6) is the body; if the solve can't meet the shoulder constraints on it, the rig changes her body, not the rules.

**The hold falls out:**
- the hands' relation through the turn;
- how far her hand swivels or turns on his;
- the inverted hold's final angle.
All three are outputs, shown to the human in the same five views as QH8c3.

## 203. 2026-12-09 — The tuck ends with his hand inverted and the cup facing down, her fingers still in his cup at its other end, her hand pivoting in the cup about his palm's normal; the shoulder model stays (agent, from human interventions 75; for M5)

Decisions 108, 111, 202; human interventions 42, 60, 61, 64-66, 69, 74, 75.

**Confirmed:** round 27's shoulder model:
- her arm turns with her body;
- her elbow is out, never across her front.

It stays for the tuck's entry and exit, beat 84 and the class tucks.

**Withdrawn:**
- decisions 202's "the hold falls out" for the tuck's end hold;
- its "his hand stays as played, with the small turn about his forearm the joints need".

**The tuck (at 60 first), as the human set it:**
1. **The connection is the cup throughout.**
   - Her fingers are in his cup from the push to the end: his fingers curled, as decisions 108/111 define the grip, with nobody grabbing.
   - At the push his palm faces forward with his fingers up, and her fingers hook loosely over his fingertips into the cup (human interventions 60, 61).
   - The hands don't part (human interventions 64/65).
2. **Her hand pivots in his cup about his palm's normal,** through a point just above his palm's surface. Her fingers swivel flat in the cup like a compass needle, about 180 degrees in all, and come out at the cup's other end. That pivot is the hands' only large relative motion; their contact and finger shapes may adjust within the human's rules.
3. **His hand turns over as a result.** At the end:
   - his palm faces away from her;
   - his fingers point away from both partners;
   - his thumb is down;
   - the cup faces down, with her fingers still in it at its other end.
   His arm (shoulder, elbow, forearm, wrist) is solved for it, under a shoulder model like hers.
4. **Joints.**
   - Both arms stay inside the injury line (`scripts/m5/joints.py`, hard).
   - His end pose is expected past the natural tier: "at the edge of what feels comfortable for the lead". That's reported, not failed.
   - If no injury-free arm reaches the inverted hand, that goes to the human with the numbers. The limits don't move.
5. **Unchanged:**
   - her shoulder model (S1-S4, K1-K4);
   - the contact of record on hand plus forearm skin;
   - the human's rules: never sandwiched, his index never over her hand's back, at most 3 mm deep, touching throughout;
   - the between-frames guard.

**The ways out of the inverted hold:**
- rotating the hand during an underarm pass;
- a brief release during a sugar push;
- a free spin;
- letting go after the J for a whip, after which his hand is on her back.

Which one applies depends on the move after the tuck in the dance (QH8a6 at 60: e60b), and comes after the tuck itself.

## 204. 2026-12-09 — The tuck's connection: the cup at the push, palm to palm through the pivot, the cup again at the end from its other end (agent, from human interventions 76; for M5)

Amends decisions 203's first point ("the cup throughout"). The hands stay connected the whole tuck:
- **At the push (2.75 at 60):** the cup. His palm faces forward with his fingers up, and her fingers hook loosely over his fingertips into the curl (human interventions 60, 61).
- **Through the pivot, mid-move:** palm to palm. Her palm lies flat on his while it turns about his palm's normal, through a point just above his palm. His fingers may open from the curl.
- **At the end:** her fingers back in his cup, at its other end. His hand is inverted, as decisions 203 sets it.

When the palms meet and when the cup re-forms are the solve's output, shown on the key sheets. Everything else in decisions 203 stands.

## 205. 2026-12-09 — Through the pivot the hands are fingers to fingers, turning about the index and middle fingers' proximal phalanges (agent, from human interventions 77; for M5)

Amends decisions 204's middle phase. Through the pivot, mid-move, her fingers lie flat against his, fingers to fingers, not palm to palm. Her hand turns against his about the normal to that contact, through the proximal phalanges of the index and middle fingers (both hands' index and middle fingers overlap there).

That is the "slightly above the palm" of human interventions 75. The pivot point is marked on round 28's checkpoint still. The cup at the push, the cup again at the end from its other end with his hand inverted, about 180 degrees of pivot, and the hands always connected all stand (decisions 203, 204).

## 206. 2026-12-10 — The tuck's end: his cup facing inwards and her thumb up, the rest falling out of the solve (agent, from human interventions 78; for M5)

Amends decisions 203's point 3: his hand inverted with palm away from her, fingers out, thumb down and the cup facing down.

At round 28's checkpoint that end was out of her arm's reach at 7.15 on QH8a6's bodies: shoulders 1.08 m apart, her internal rotation 103 against 70. The human revised it:
- his cup faces inwards (toward the middle between the partners), not straight down;
- her thumb is up;
- the motions stay those of decisions 203-205: the cup at the push, fingers to fingers through the pivot about the index and middle proximal phalanges, her fingers back in his cup at its other end.

How far his hand turns over and how far her hand pivots fall out of the solve, on the dance's own bodies and distances, with no body change. The joint check's injury line is hard, and past the natural tier is reported.

**The cup and the sandwich rule (the agent's call).** The human's rule stands: never sandwiched. The cup stays loose:
- her fingertips rest against the inside of his curled fingers, not pinched against his palm or thumb;
- nobody grabs (decisions 108/111).
If no loose cup seat passes sandwich.py, that goes to the human with the numbers; the rule isn't exempted.

## 207. 2026-12-10 — Her turn is carried by the hands rising and her hand turning further in his; the agent's calls in round 28 (agent, from human interventions 79; for M5)

Decisions 202-206; human interventions 74-79.

**From the human (human interventions 79).** Her chest turns about 388 degrees clockwise from above. The connected hands carry it between three things: her arm circling over her head, her hand's pivot in his, and his hand turning. In round 28, his forearm runs out first.
- **The joined hands rise.** Through her turn (about frames 1250-1290 at 60) they may go up to about 45 cm above the danced path, eased in and out. That lets his shoulder turn with her.
- **Her hand turns further in his.** The pivot may run past the cup's other end, with seats to about -270 in the library's sense. Her hand may also swivel more freely around his fingers. The end still falls out of the solve with decisions 206's soft targets.
- **Not chosen:** more from her arm, and his arm at the edge of its range. Past the natural tier stays reported, but the solve isn't steered there.

**The agent's calls in round 28, kept:**
- **The direction.** Her hand pivots clockwise as she sees it, as confirmed in human interventions 74 (decisions 202), not decisions 200's counterclockwise. So under the raised hands the pivot carries her turn with his palm facing up and her hand flat on his. The pivot axis is a soft target near the vertical while she turns fast.
- **The joined hands** may move off the danced path. Sideways and forward/back stay within 30 cm; up now goes to about 45 cm (above). The bodies, feet and the distance between them stay as danced.
- **The cup at the push** stays near the played seat (θ about -45.7). It may move up to 30 degrees if the turn or the lead-in needs it, and any move is reported.
- **A lead-in** of about 7 frames from the rig's incoming pose (1225, count 2.4) into the cup at the push. It runs under the same hard lines. The rig's incoming pose isn't a cup: her hand is 125 degrees off the seat. This takes the place of the hand-off item left open in production log 184.
- **Forearm winding is tracked.** Each arm's pronation is carried per state, and its change per frame is limited, so a forearm can't wind past its range and flip the elbow between frames. Round 28's tables couldn't see this, and every palm-up run flipped his elbow at 1272-1279.
- **Hard at every frame and between frames, for both arms:** the injury tier, the shoulder models K1-K4, no flips, his index never over, never sandwiched, and the cup loose.

**To name to the human with the next clips:** QH8d's late turn, at 5.15-6.95, ran counterclockwise, against decisions 202, with the palms edge-on. The human wasn't told when QH8d was shown.

## 208. 2026-12-10 — A comfort bias through the turn: both arms inside their natural ranges and away from their limits until the end; the cup stays the end's target (agent, from human interventions 80; for M5)

Decisions 202-207; human interventions 74-80.

**Through her turn** (from the push at 1232 until her chest's turn is done, about 1300 at 60), for both arms:
- **Inside joints.py's natural tier at every frame, as a hard line.** In D29 his wrist was bent back about 90 degrees at 1280-1288, and her wrist flexion and K4 sat within 0.1-1.4 of their limits. That is what "tense" looks like in the numbers.
- **Comfort costs weighted heavily** (shoulder27's C1-C5, on him as well as her):
  - headroom to every limit;
  - shoulder axial rotation near neutral;
  - the elbow inside 15-110 degrees of flexion;
  - the wrist near neutral, against the palms' natural limits (flexion 40, extension 65, radial 20, ulnar 25);
  - the forearm near neutral.
- **The rates kept well under their limits** (C7: under about 70% of K1-K3, and of her K4).

**At the end** (after her turn, to 7.15):
- past the natural tier is allowed and reported;
- the injury line stays hard;
- "unusual at the end", as human interventions 75 described the lead's hand.

**Unchanged:**
- the hand rules, at every frame and between frames;
- the forearms' winding;
- the bodies, feet and distance as danced;
- the human's motions (the cup at the push, fingers to fingers through the pivot, the cup at its other end);
- the end's targets from decisions 206 (his cup facing inwards, her thumb up).

**Not prescribed:** the hands' path through the turn and the shape of the connection between the push and the end. D29's overhead high five, tip-over, flat hand and curled fingertips all read wrong to the human, so the solve looks for a more relaxed path rather than refining D29's.

**If comfort can't be met on these bodies** with the danced turn, the solve reports what binds (which joint, which frames, by how much) before anything is relaxed. That goes to the human.

**D29b** (built before this answer, production log 190) refines D29's path and isn't shown. Its between-frames check and finer ease carry over.

**For the next render (the agent's call):** the figure kit's skin rendered opaque at render time, so his palm no longer shows her face through it.

## 209. 2026-12-10 — Through her spin, the halo: his hand above hers, her hand turning in his with her body; clockwise only for the settle into the inverted hold (agent, from human interventions 81; for M5)

Decisions 202, 207, 208; human interventions 72, 74, 79-81.

**Why it was asked** (production log 192):
- His palm's facing decides whether her hand's turn in his helps or fights her spin.
- Round 30 freed it for comfort. Comfort turned his palm down or upright, and the library's sense (clockwise seen from behind her hand) then turned her hand against her spin, by +80 in the world. Her arm had to wind -480 for her body's -388.
- D29 kept his palm up, and the same sense carried her spin (pivot -100, his hand -119, her arm -168), but his arm was past natural at 65 of 69 frames.
- Human interventions 74 confirmed the clockwise sense for the turn into the inverted hold, with his palm forward. Carrying it through the spin with his palm up was the agent's extension in decisions 207. That extension is withdrawn.

**Through her fast spin** (about 1248-1284 at 60, counts 3.75-5):
- His hand is above hers, his palm facing down over her fingers: the pivot's axis near the vertical, pointing down.
- Her hand turns in his with her body, clockwise from above: θ increasing about his palm's normal, counterclockwise seen from behind her hand. That carries her spin, so her arm doesn't have to wind.
- Fingers to fingers through the pivot (decisions 205), flat. The library gets flat seats from -45 to about +225.

**Into the end:** her hand settles into the cup at its other end (θ ±180) in whichever sense the solve finds. A clockwise settle from past +180 is in keeping with human interventions 74. The end's targets stay decisions 206's (his cup facing inwards, her thumb up).

**Unchanged from decisions 208:**
- through the turn: both arms inside the natural tier (hard), comfort costs and rates under 70%;
- at the end: past natural allowed and reported, injury hard;
- the hand rules at every frame and between frames;
- the forearms' winding limits;
- the bodies, feet and distance as danced;
- the hands within 30 cm sideways or forward/back, and up to 45 cm higher (decisions 207).

**Round 31:**
- D1 (the halo) becomes the main line.
- D2 (palm up with his arm's natural tier as a cost) is kept only as a comparison, if it's cheap.
- If the halo can't be held relaxed either, the solve reports what binds before anything is loosened, and that goes to the human.

## 210. 2026-12-10 — Her shoulder's elevation soft through the spin and the push's ease; the hands at or above the danced path (agent, from human interventions 82; for M5)

Decisions 207-209; human interventions 79-82.

**Changed from decisions 208** (through her turn, 1232 to about 1300):
- **Her shoulder's elevation is no longer a hard natural line.** Past 144 is a heavy cost, so the solve keeps it as low as it can, and it is reported per frame.
  - Expected from round 31's single-frame minima: up to about +23 at 1262-1266, under 7 from 1268, and 1-5 in the ease at 1236-1242.
  - The injury tier holds, including high elevation with internal rotation.
- **The hands' floor stays:** through 1250-1290 the joined hands are no lower than 5 cm below the danced path. That is decisions 207's reading of "hands go higher", now confirmed against the alternative.

**Unchanged:**
- every other natural line, hard for both arms through the turn;
- comfort costs and rates under about 70%;
- past natural allowed at the end, injury hard;
- the hand rules at every frame and between frames;
- the forearms' winding;
- the bodies, feet and distance as danced;
- the halo through the spin (decisions 209);
- the cup at its other end as the end's target (decisions 206).

**Round 31's no-floor route** (dp31p9) is a diagnostic only, not a candidate. The candidate path is the one with the floor.

## 211. 2026-12-11 — The tuck's bodies re-timed for the hold: her spin earlier and gentler, his upper body turning with her (agent, from human interventions 83; for M5)

Decisions 199, 202, 208-210; human interventions 69-70, 81-83.

**Why** (production log 193): in rounds 28-31, every way of holding the hands broke on the bodies as danced.
- Her chest barely turns before 1252, then spins at 15-17 degrees a frame.
- His chest turns only -24 in all.
- So her hand's turn in his can't keep time with her body:
  - with his palm up, his arm leaves its natural range;
  - with the halo, her arm takes the pivot before she turns, and the settle while she still spins.
- Decisions 202 left the rig free to change her body when her shoulder can't follow. Decisions 208 had kept the bodies as danced. The human has now chosen the bodies.

**The change** (the tuck at 60 first):
- **Her chest's turn:**
  - starts earlier, from the push's follow-through rather than about 1252;
  - peaks at about 10-12 degrees a frame;
  - has the same total (about -388) and arrives at the same pose by the same count;
  - still reads as driven by his push (decisions 199).
- **His upper body** (spine and shoulders) turns more with her through her spin, more than the danced -24. His feet stay planted.
- **Kept:**
  - both partners' feet;
  - the distance between them;
  - the push at 1232;
  - the music timing;
  - the poses from 1300 on;
  - the lead-in before 1232.
- **The rig delivers a few variants** of the onset, the peak and his turn, with their body dumps. The hold reads frame by frame which variant opens a halo path, and solves on the best.

**The hold's rules are unchanged:**
- the halo (decisions 209);
- her elevation soft (decisions 210);
- every other natural line hard through the turn, injury hard;
- the hand rules at every frame and between frames;
- the forearms' winding;
- the hands at or above the danced path;
- the cup at its other end as the end's target (decisions 206).

Beat 84 and the class tucks follow the same re-timing once the tuck at 60 holds.

## 212. 2026-12-11 — His arm's natural range soft through the spin; the end a cup facing in with her thumb up, past the cup's other end (agent, from human interventions 84; for M5)

Decisions 206, 209-211; human interventions 78, 81-84.

**Why** (production log 195): in rounds 31 and 32 his arm stayed inside its natural range at every frame while hers crossed the injury line, at the spin's start, in the settle and as the push's cup eases out. The hold's speed limits weren't the cause: loosened, the fine read still injured her arm. Round 31 found his natural range forcing the hands' turn ahead of her body (the pivot at +70 or more by 1250). At the end, the cup at its other end can't have her thumb up with the cup facing in while both arms are natural; cups 50-90 degrees further on can.

**Changed from decisions 210-211:**
- **His arm's natural lines are heavy costs through her turn** (1232 to about 1300), as her shoulder's elevation has been since decisions 210.
  - The solve keeps him natural where it can.
  - Every frame past natural is reported with the line and the amount. These become faults named to the human.
  - Injury stays hard for both arms, including high elevation with internal rotation.
- **The end's target** (decisions 206 and human interventions 78):
  - his cup facing in (to_middle under 45);
  - her thumb up (up_dot over +0.5);
  - both arms natural at 1312-1320.
  - The cup may sit past its other end in the settle's clockwise direction. On round 32's end screen that means lib28 B -230 to -270, which is +130 to +90 on the halo's scale.
  - The settle may run on after her spin stops (about 1290-1312).
  - The cup at its other end is no longer the end's target. This replaces decisions 210-211's "the cup at its other end as the end's target".

**Unchanged:**
- the halo through the spin, with clockwise only for the settle (decisions 209);
- her elevation soft and every other line of hers hard (decisions 210);
- the hands at or above the danced path (decisions 210);
- the hand rules at every frame and between frames;
- the forearms' winding;
- D29's speed limits: hands 20 (hers) and 15 (his) a frame, anchor 0.06, forearms 15 (his) and 21 (hers);
- round 31's halo lattice: pivot steps to 20 a frame, 3 anchors a step.

**The bodies:**
- T1 (decisions 211, production log 194) stays the candidate.
- Today's danced bodies (QH8d) and T2-T3 are screened beside it, because his arm's softer range may open them.
- If the danced bodies pass as well as T1, they are preferred: they keep her wind-up into the push, the one thing the re-timing lost.

## 213. 2026-12-11 — The hands turn in opposite directions through the tuck, seen from above: hers clockwise with her body, his counterclockwise into the turned-over hold (agent, from human interventions 85; for M5)

Decisions 203-206, 209-212; human interventions 72-85.

**Why:** in every hold from D29 to round 33, both hands turned clockwise with her spin (seen from above), and in the halo rounds both then unwound. Her hand ran ahead of her body at the spin's start and came back at its end, which is where her arm crossed the injury line. His hand never turned over. The human: "in practice they do rotate in opposite directions, which is how they end up in the inverted hold", seen from above.

**The rule through her turn** (from the push at 1232 to the end), in world turns about the vertical, seen from above:
- **Her hand turns clockwise, with her body.**
  - It does not turn back counterclockwise beyond a small allowance for noise.
  - It keeps to her body's turn closely enough that her arm stays in its range: round 27's shoulder model, "her arm turns with her body" (human interventions 75).
  - It does not run ahead of her body before her body turns.
- **His hand turns counterclockwise, against hers.** It does not turn back clockwise beyond the same allowance, and it reaches the turned-over end.
- **The hands slide past each other by the sum.** The pivot about his palm's normal runs on past a full turn as the sum needs.
  - The contact stays as human interventions 75-77 have it: the cup at the push, fingers to fingers through the pivot (about the index and middle proximal phalanges), her fingers in his cup's other end at the end.
  - Human interventions 81's halo (his hand above hers through her spin) stands: it is where the hands are. Which way each turns is now set here.
- **The end** (human interventions 75 as softened by 78):
  - his hand turned over, palm away from her;
  - his cup facing inwards;
  - her thumb up;
  - her fingers in his cup's other end.
  - His arm may be past natural at the end (human interventions 75: "awkward ... at the edge of what feels comfortable for the lead"). Hers stays natural. Injury stays hard for both.
  - This corrects decisions 212's end criteria, which left out his hand turning over.

**Unchanged:**
- his natural lines soft through the turn (decisions 212);
- her elevation soft and her other lines hard (decisions 210);
- the hands at or above the danced path;
- the hand rules at every frame and between frames;
- the forearms' winding;
- D29's speed caps;
- clockwise-only for the settle (decisions 209) gives way to this rule: neither hand turns back.

**The bodies:** the danced bodies (QH8d) and T1 (decisions 211) both. QH8d is preferred if they're about equal: it keeps her wind-up into the push.

## 214. 2026-12-11 — His upper body reaches in over her spin; the push's ease turned the right way (agent, from human interventions 86; for M5)

Decisions 211-213; human interventions 83-86.

**Why** (production log 197): from about count 4.5 she spins too far from him for his hand to be over her head. A point over her spin axis at the joined hands' height is about 67-73 cm from his left shoulder over 1264-1284. His arm and hand reach about 68-70 cm to the contact. So the joined hands sit 15-30 cm off her axis, and her arm has to swing round under them. With the hands over her axis, her arm has natural states turning with her body.

**The change** (the rig, on the danced bodies QH8d, which keep her wind-up):
- **His reach:** through counts 4-5.5 (about 1257-1287), his upper body comes toward her so a point over her spin axis is comfortably inside his reach, with his elbow bent and not straight.
  - The rig makes two variants:
    - **R1:** a lean from his hips and spine, his feet as danced;
    - **R2:** the lean with a small step of his feet toward her.
  - Each eases in before count 4 and out after 5.5, back to the danced pose by about 1300.
  - Her body, feet and path are as danced.
- **The checks:**
  - his head and chest clear of hers;
  - his balance plausible: his centre of mass over his feet's support for R1, and the step placed as a step for R2;
  - no new body overlaps;
  - the distance from his shoulder to the point over her axis, frame by frame, set against his reach.
- **The hold's start (the agent's own fix):** the library's ease from the push's cup into fingers to fingers turned her hand about 93 degrees against the rule of decisions 213. It is rebuilt to turn each hand its own way: hers clockwise, his counterclockwise, seen from above.

**Unchanged:** decisions 213's rule and end; his natural lines soft; her elevation soft; the floor; the hand rules; the forearms' winding; D29's speed caps; round 31's halo base (dth 20, na 3).

If his reach opens the spin, beat 84 and the class tucks follow the same way.

## 215. 2026-12-11 — The tucks parked; rig round 42 goes on past the tuck gate to the install (agent, from human interventions 87; for M5)

Decisions 148, 154, 208-214; production logs 188-200.

**Why** (production log 200): eight rounds (28-35) each moved where the tuck's hold fails, and none passed.
- Under human interventions 85's directions, nothing continues past count 3.65 at beat 60, on any body.
- Her forearm at 2.8 times its cap opens that frame only by winding in the push's cup, and it blocks again at 4.45.
- The solver's model (her hand stepping between fixed seats on his) can't start the turn under the human's rules.

**Parked:**
- **Beat 60** (lead2/follow3) plays D29 (the rig's QH8e_D29, production log 189).
  - It has no injury frame in 1235-1320.
  - Its faults are named when shown: human interventions 80's four stretches, the past-natural frames, the sandwich at 1289.
- **Beat 84 and the class tucks** keep the rig's hands as played (QH8d).
- **The install gate still applies to every tuck:**
  - no wrist past the injury line, whether or not a shot sees it (decisions 178);
  - never over and never sandwiched (decisions 154).
  - The rig reports any parked tuck that fails it, and the agent decides that one before anything is installed.

**Kept for the return** (in the logs and `scratch/m3_dance/grip2/m28/`, not played):
- human interventions 85's opposite rotation;
- the push's ease 0 short (lib35_0S), which starts the pivot;
- his reach (R1, R2, R2h) and R2e's end, solvable with his lean held on;
- the end's anchor in front of his sternum;
- the binds by frame;
- the idea not tried: her hand turning freely in his loosely closed fingers, with no fixed seats.

**Next:** rig round 42 goes on past the tuck gate (decisions 148, 154):
- the rest of its open items;
- then the class, D, the clones and the crowd solved, installed and the animatic re-rendered once.

The rig scopes it first, and the agent reviews the plan before the build.

## 216. 2026-12-11 — Her hand turns in his loosely closed fingers, rig-wide; free arms limited; the static poses and beat 60's bridges fixed (agent, from human interventions 88 and production log 201; for M5)

Decisions 154, 178, 215.

**Why** (production log 201): the install gate on the parked base fails joints.py's injury line on every tuck and hand-off except D29's own 1235-1320. It also fails on 26,946 arm-frames of the installed song. Her hand is fixed in his while she turns, so her forearm winds past its range. The agent re-measured two samples itself.

**The grip (the human's call, human interventions 88):**
- Wherever her joined arm would pass the line as she turns, her hand turns in his loosely closed fingers, about her palm's normal. It is built once in the rig's hold solve, for every joined pair.
- Where it isn't needed, the M/I tables (decisions 154) stand.
- Kept:
  - the cup;
  - seated;
  - nobody grabs;
  - never over;
  - never sandwiched;
  - contact within the tucks' 3 mm.
- How much her hand turns, and when, falls out of keeping both arms inside the line, with the natural tier preferred.

**The agent's rulings** (within decisions 178):
- **Free arms** get one generic limit in the arm solve: the forearm's turn held inside the line, the rest carried by the shoulder and wrist.
- **The static poses** are fixed as poses:
  - the prelude leads' left forearms (about 130 supinated);
  - the freeze and bridge leads' right forearms (0.5 past).
- **Beat 60's lead-in (1220-1230) and exit (1321-1340) are fixed in the bridges, not named.** D29 itself is untouched.

**Next** (production log 201's order):
1. The rig's stage 6: the grip turning, gated on the 17 windows. Clips go to the human: beat 84, a class swivel (171), the whip at 203, a hand-off (179).
2. The remaining fixes.
3. The crowd's tables.
4. The freeze.
5. The solve and its gate, shown to the human before the install.
6. The install.
7. The re-pin and re-render.

The rest of the plan's questions for the human are asked at their step:
- the cloth rule;
- her wrist in the lean;
- the whip's B;
- the rings;
- the downward turn;
- the free spins;
- storage before the re-render.

## 217. 2026-12-11 — The grip's turn is about her hand's own length, not her palm's normal (agent, from human interventions 90; for M5)

Decisions 216.

**Why** (the rig's stage 6 diagnostic, to be logged with the stage):
- With her palm on his, a turn about her palm's normal is her wrist's radial and ulnar deviation. It doesn't change her forearm's twist.
- At beat 84 it cleared none of the failing frames (51 to 50).
- A turn about her hand's own length clears 1707, 1713, 1779, 1788 and 1797 at +45 to +165 degrees.

**The change to decisions 216:**
- **The turn's axis** is her hand's own length, through where the hands meet, inside his loosely closed fingers, his hand above hers.
- **Her palm leaves his where the line needs it:** edge, then the back of her hand against his fingers.
- **Where it isn't needed,** the hold stays palm to palm and the M/I tables stand.
- **How much she turns, and when,** falls out of keeping both arms inside the line, with the natural tier preferred.
- **The contact rules hold:** contact within 3 mm; never over; never sandwiched (now checked with her palm off his too); nobody grabs (his fingers loose round hers, not closed on them).

**Not fixed by any hand turn:** beat 179's hand-off fails mostly on her shoulder's external rotation (to 126). That goes on step 2's list, in the hand-off's arm path or timing.

**Unchanged:**
- beat 60's D29 (1235-1320), pinned;
- decisions 216's other rulings (the free arms' limit, the static poses, beat 60's bridges);
- production log 201's order.
- The first clips (beat 84, a class turn, slowed close-ups of the hands) go to the human before the rest of stage 6.

## 218. 2026-12-12 — Her hand turns against his open hand; his fingers may rest on the back of her turned hand if they don't hold it (agent, from human interventions 91 and production log 203; for M5)

Decisions 154, 216, 217.

**Why** (production log 203):
- The turn about her hand's own length (A21) clears beat 84's forearm and wrist: 51 injury frames to 6, the base's own shoulder frames. Never sandwiched and nobody grabs hold.
- On the rig's rigid hand models, his fingers closed round her hand (C1-C15) or round her fingers (D1-D11) press into her, sandwich her, close on her, or take an arm past the line.

**The grip through the turns (the human's call, human interventions 91):**
- **Where it applies:** wherever her joined arm would pass the line as she turns.
- **The turn:** her hand turns about its own length against his open hand, his fingers as the table has them, as in A21.
- **What gives way there:** decisions 216's cup, and decisions 217's "inside his loosely closed fingers".
- **Elsewhere** the M/I tables stand.

**His fingers on the back of her turned hand** (the agent's reading in stage 6, now the human's rule):
- **A turned frame** is one where her palm isn't the side touching him. turned6.py reads this from the share of her palm side within 3 mm.
- **On turned frames,** his fingers (the thumb included) on the back of her hand pass only if:
  - contact.py's deepest is within 3 mm;
  - the mouth of his hand, less her finger's thickness, is at least 5 mm;
  - nothing of his touches her from the opposite side (sandwich.py's facing test).
- **On palm-to-palm frames,** sandwich.py's "index never over" stands.

**Kept:**
- contact within 3 mm;
- never sandwiched;
- nobody grabs;
- the injury line blocks installing;
- beat 60's D29 (1235-1320), pinned;
- the no-turn check: all 17 windows equal to XG within 0.01 mm;
- the clips' turn cap of 360 deg/s;
- decisions 216's other rulings.

**Next** (the rig's stage 6, then production log 201's order):
1. Beat 84 on A21 with the gaps closed: joined at least XG's 118, including 1699-1704 and 1770-1785.
2. 171's contact brought to at least XG's (sandwiched 1 and 3, past 3 mm 6 and 7), with the gaps at the hold's end closed.
3. The whip at 203.
4. The grip built for every joined pair, and the 17-window gate against XG.
5. Clips to the human at each stop.
6. Her shoulder at 84, 171 and 179, and follow2's free arm before 171's hold, stay on step 2's list.

## 219. 2026-12-12 — His side of the hold reads her unturned arm; the arm gate is the base's for him; her turned hand comes into a hold at the turn's own rate (agent, from production log 204; for M5)

Decisions 216-218.

**Why** (production log 204):
- Her turned arm steered his hand's search: the table read her forearm, wrist and slope as played. That moved his elbow by whole scan steps; at 171, lead0 Left went from 113 to 130 injury frames.
- A21's lower counts on three of his arms came through the same coupling. They were luck, not a fix.
- Her hand flips 61-167 degrees in one frame at the first frame of four holds, in every run since A21. The played turn starts at the scan's best where the free frame before it is unturned.

**Rulings:**
- **His side of the hold** reads her arm solved to the table's own hand (`his_ref_arm`). Her played arm is untouched.
- **The arm gate, every window:**
  - his arms equal XG's within 0.01 mm;
  - her arms no arm over XG's count, and none over the best run's;
  - frames over XG named.
- **Her turned hand comes into a hold** from the free frame's turn at no more than 12 degrees a frame, as it goes out. Frames the ramp leaves past the line must be XG's own.
- **No new hand flips:** no hand turns over 45 degrees in a frame where XG's doesn't (`handflip6.py`, every hand, every window).
- **At 171's release the injury line wins over the hands' contact:** the turn runs on through the release, and the early parting (to 84 and 72 mm) goes to step 2 with her arm's path into and out of holds.
- **The skinned final pass is not built in stage 6.** The rigid-versus-skinned depth (lead5's 3526-3536 press) goes to step 2.
- **The machine:** the time box gives way to the runner rule. While another project renders, the rig waits; if waiting would pass the box, it stops and reports.

**Kept:** decisions 218 in full.

**Next:**
1. Stage 6 step 5: the ramp-in, one configuration for both beats, the gates above.
2. The whip at 203.
3. The 17-window gate against XG with the no-turn check.
4. Production log 201's order.

## 220. 2026-12-12 — The ramp's own frames may stay the base's; a turn ramping toward a need it can't reach cleanly drops that need; the leak across passes is found before the 17-window gate (agent, from production log 205; for M5)

Decisions 218-219.

**Why** (production log 205):
- The flip at a hold's start (decisions 219) was what cleared two of the base's own injury frames (1723 at 84, 3568 at 171).
- A ramp from the table's own hand can't clear them.
- A ramp toward a need at a hold's last frame takes 1714 past the line where the base is clear.

**Rulings:**
- **The run of record is E22** (`cfg/XG6E22.json`) at both beats. Her arms: no arm over XG's count, none over E22's.
- **Frames the ramp leaves past the line** may be XG's own, even where a flip had cleared them.
- **A need a ramp can only reach** by turning a clear frame past the line is dropped: that frame stays the table's own. This is the end-side counterpart of `start_reach`.
- **His arms stay XG's within 0.01 mm.**
  - The leak across the window's passes (lead5 to 92 mm at 84 in some runs; lead6's 1.07 mm at 1800) is found and fixed before the 17-window gate.

**Kept:** decisions 218-219.

## 221. 2026-12-17 — The diagnostic stays off on runs of record and null tests match the base's flags; the cup's meeting reads her unturned hand; installs use the gated bake itself; frames past the line after 171's release block the install (agent, from production log 207; for M5)

Decisions 218-220.

**Why** (production log 207):
- The parked base XG was run with `ARM_DIAG_FULL=1`. That diagnostic's "not played" scan sets her arm bones, and moves her played arm by 0.01 to 0.14 mm.
- The runs of record since E16 ran without it. That was the whole of the null test's misses: 0.03 mm at 84, 0.12 to 0.14 mm at 171.
- At 171, E25 run with the diagnostic moved follow2's hand by up to 30 mm and follow0's by 12 mm against E22. lead0/follow2's sandwiched frames went from 3 to 7. The turn table's choices tip on a tenth of a millimetre.
- lead6's 1.07 mm at 1800 was the last pass's cup meeting (round 41e) reading follow0's turned fingers.
- follow0 Right at 171 is past the line at 3594-3596 and 3600, just after lead5/follow0's release, where XG is clear. This has been so since E22 at least. It is the turn running on through the release (decisions 219) as her hand unwinds.

**Rulings:**
- **The code of record is E25:** `end_reach` (decisions 220) and `meet_ref`. Where the grip turned her hand, the cup's meeting reads her hand as the table had it, so his hand doesn't follow her turn. The snapshot switches (E24) stay off; they changed nothing.
- **`ARM_DIAG_FULL` stays off** on every run of record, gate run and install.
  - Null tests run with it on, as XG was, so they test the machinery and not the flag.
  - Its bug goes to step 2's list for the freeze. Once it is fixed, XG is re-run.
- **The run of record becomes E25 without the diagnostic (E25n)** at both beats, if its bakes pass `gate8.sh` against E22.
- **Every gate is measured on the configuration that is installed, and the install uses the gated bake itself.** Any change, even a diagnostic, means the gates are run again.
- **follow0 Right 3594-3596 and 3600 at 171 block the install**, as 1714 did. They go to step 2 with her arm's path into and out of holds. 3600, the window's last frame, is checked in the 17-window gate's overlap.
- **The leak across passes in E19** stays parked: it lies in the plans the passes build, not in carried state. The 17-window gate will show whether E25 meets it.

**Kept:** decisions 218-220, with his arms XG's within 0.01 mm.

## 222. 2026-12-17 — The whip at 203 keeps its turn and goes back for contact; right to right stays apart; his hand may move off her turned hand to keep apart; a survey of every window before more fixes (agent, from production log 209; for M5)

Decisions 170, 218-221.

**Why** (production log 209):
- On window v (verse3, the whip at 203), E25n takes her arms from 592 injury frames to 361, with no frame past the line where the base is clear, and the null test passes.
- But the whip's hold (lead6/follow1) has 12 sandwiched frames against 1, presses to 8.9 mm, and 7 kinks in her arm.
- lead3/follow5 has three times the base's new fails and twice its presses.
- lead6's right hand moves up to 23 mm where her right hand turns near it.
- 84 and 171 each took five steps of fixes, one window at a time.

**Rulings:**
- **The turn stays at v; the contact is what gets fixed.** Nothing at v is shown or installed until the whip and lead3/follow5 are no worse than the base, under human interventions 91's rules.
- **The right-to-right pair (lead6/follow1)** is kept apart, as decisions 170 has it, so fewer touching frames there is a gain.
- **His arms stay the base's within 0.01 mm, with one exception:** his hand may move off her turned hand to keep apart, if his arm adds no injury frame, snap or kink. A read that pulls him toward her turned hand is not that exception; it reads her hand as the table had it (`meet_ref`).
- **Survey before fixing:** E25n runs on all 17 windows, with the null tests (diagnostic on), and is baked over every joined pair. Holds the base's gate never baked are baked for the base too. The fixes are then grouped by cause, and the 17-window gate follows them.

**Kept:** decisions 218-221.

## 223. 2026-12-17 — Every joined hold is the gate; the turned hand's fit in his cup is fixed first; lead6's hand at v is the keep-apart exception (agent, from production log 210; for M5)

Decisions 170, 218-222.

**Why** (production log 210):
- The survey of all 17 windows on E25n passes every null test exactly.
- Her arms come to 5878 frames past the line against XG's 8581, summed over the 16 windows (31% fewer). 89 frames are new, in 14 ranges. His arms are XG's.
- But XG's gate measured only 14% of held frames: 153 of 200 holds were never baked.
- On those holds her turned hand doesn't sit in his cup. E25n adds 1544 new fails, 1500 sandwiched frames and 1660 frames past 3 mm over XG, on 88 hand pairs. Nearly all fall where that pair's turn is played.
- One new flip (b follow1 2758), and four of XG's own flips grow (to 4-12 degrees more).
- lead6's right hand at v is the keep-apart (own_apart) pushing less than XG's, because her turned hand is less in the way. It adds no injury frame, snap or kink. It adds one elbow step over 3 cm (3.16 cm at 4162), inside XG's own run at 4159-4161 and under the window's largest (3.51 cm).
- Correction to decisions 222's Why: 592 to 361 at v counts every arm. Her arms alone go from 443 to 212, and his are 149 in both.

**Rulings:**
- **lead6's right hand at v is decisions 222's exception.** His arm may add a one-frame step over 3 cm, if the step continues a run of the base's own steps and is no larger than the window's largest step. The other right-to-right moves (lead4 R at c, t74, r, t22, t126 and t179; lead6 R at t179) get the same ruling once each is traced to own_apart.
- **Every joined hold is the gate,** not just XG's 104 pieces. A pass is judged per hand pair, over every held frame where either dancer is off the base. The 17-window gate before the install is this survey's.
- **The fix order:**
  1. Her turned hand's fit in his cup comes first. Fold in his left hand's small draw toward her turned hand, given meet_ref's treatment, and the turn's seat step on the release ramp. Develop it on the worst unbaked pairs and on v's whip and lead3/follow5, then judge it on the full survey. The ramps (24% of turned frames, where XG's arm was clear) are one lever.
  2. His hand at the two hold edges (t179 3552, t185 3833-3834), in the same pass if it stays small.
  3. Her arm under the turn, after 1: the 14 ranges, the new flip, the kinks, and XG's own flips that grow.
  4. The right-to-right traces and the 0.011 mm at e, traced in the same step.
- **The bar for the fit:**
  - every hand pair no worse than the base on sandwiched, index over, new fails, no way out and past 3 mm;
  - her arms with no new frame past the line beyond the 14 ranges, which go to step 3;
  - his arms the base's, except under decisions 222's exception.

**Kept:** decisions 218-222. Nothing is installed or shown before the 17-window gate passes.

## 224. 2026-12-18 — No E26 passes and E25n stays the run of record; the right-to-right moves pass; the fit gets a new seat (E27: the roll, his fingers together); if that fails, the choice goes to the human (agent, from production log 211; for M5)

Decisions 170, 218-223; human interventions 91.

**Why** (production log 211):
- The rig tried three fixes for the fit on the seven development pairs:
  - gap slabs (E26a);
  - his fingers opening (E26b);
  - pushing out of the gap (E26c).
- None meets decisions 223's bar. E26a and E26c barely change the poses. E26b cuts presses past 3 mm, but it adds sandwiches and index-over almost everywhere and moves his fingertips up to 66 mm.
- The faults are her turned hand's edge between two of his fingers at 5 to 30 degrees of turn: his finger on the back of her hand and the next one on her palm. Turning about her hand's centre line drops one edge by half the hand's width times the sine of the turn (about 10 mm at 15 degrees) into the gaps of his open, spread hand. A push from the contact moves her into the next finger.
- All six right-to-right moves (C) are own_apart and meet decisions 223's step rule. Checked by the agent.
- His left hand's small moves (E) come from the table placing his arm from what the hold carried from the frame before. They are not the cup's meeting read, and they are at most 3.7 mm.
- D's two spots are tuck edges with her hand turned. Their causes weren't found.

**Rulings:**
- **E25n stays the run of record.** E26's switches stay off, and its code stays in `fz6_e26/` as a record. meet_ref_any (F's fix at e) is kept for testing.
- **C passes** as decisions 222's exception.
- **E and D stay on the list, after the fit.** His 0.01 mm gate stands.
- **E27, a new seat, on the same seven pairs, under the same bar:**
  - **E27a, the roll:** her hand turns about the edge that stays on his fingers, not about its centre line.
  - **E27b, his fingers together:** where her hand turns, his fingers close their spread toward his middle finger.
    - His hand stays open and does not curl (human interventions 91).
    - His fingertips may move off the base under decisions 222's exception (no injury frame, snap or kink), with the moves reported.
    - The human sees it in a clip before any install.
  - **E27c:** both.
  - The full survey runs only if one of them meets the bar on the seven pairs.
- **If no E27 meets the bar, the choice of how to go on goes to the human.** The options would change what the dance looks like:
  - turn her hand only where contact holds;
  - give up the turn on some holds;
  - park the turn as the tucks were (human interventions 87).

**Kept:** decisions 218-223. Nothing is installed or shown before the 17-window gate passes.

## 225. 2026-12-18 — No E27 passes and E25n stays the run of record; the choice of how to go on goes to the human (agent, from production log 212; for M5)

Decisions 218-224; human interventions 87, 91.

**Why** (production log 212):
- The rig tried a new seat for her turned hand on the seven development pairs:
  - her hand rolling on the edge that stays on his fingers (E27a);
  - his fingers closing their spread (E27b);
  - both (E27c).
- None meets decisions 223's bar on any pair. Checked by the agent from the raw json.
- **The roll is the best fit the turn has had.** Against E25n it about halves the contact faults: sandwiched 283 to 142, index over 244 to 71, new fails 289 to 139 (the agent's count). But it stays far worse than XG (25, 10, 13).
  - On about 1 turned frame in 7, her hand's edge sits between two of his fingers.
  - On about 1 in 8, it presses past 5 mm (XG: 1 in 50).
  - The seat runs after the turn and sets her hand back to the table's depth, so the edge goes back toward his finger gaps.
- **His fingers closing pinch the edge** that is already in the gap, so E27b and E27c are worse than E25n.
- **The roll adds frames past the line on her arms:** w follow0 Right 1068-1071 and a follow3 Right 1820.
- **The turn cuts her arms' frames past the line by about a third, not to zero:**
  - 39% on these six windows (XG to E27a);
  - 31% song-wide on E25n (production log 210).
  - So the injury line blocks the install with or without the turn, until her arms' paths into and out of the holds are fixed (production log 201's step 2).
- **Stage 6 has outrun its plan:** it was planned at 1-2 days and has taken 11 steps.
- **The binding is the seat model:** her hand, a rigid body, set on his rigid open hand by a depth table. On these hand models that is what binds, as the solver's model did at the tucks (human interventions 87).

**Rulings:**
- **E25n stays the run of record; nothing is installed.** E27's switches stay off, and its code stays in `fz6_e27/` as a record. No survey, no clips.
- **His fingers closing (E27b) is dropped.** If his fingers are used again, the switch's 30-degree cap and the joint reading (up to 35.6 degrees, two crossing frames) are settled first.
- **The choice of how to go on goes to the human now** (decisions 224). The options:
  - **Keep the roll, its faults named** (the agent's recommendation): her hand's edge between his fingers and the deeper presses become named faults, which the human judges by eye in clips before any install.
    - The brief's guardrail puts injury first, and it lets merged hands stand.
    - Next would be the roll on all 17 windows and the arm frames it adds, then clips.
  - **Turn only where it fits:** her hand turns only as far as it sits cleanly in his hand, frame by frame, and more of her arm stays past the line.
    - Untested.
    - The angles that fail (5-30 degrees) lie on the way to every larger turn, so it may keep little of the arm fix.
  - **Park the turn, as the tucks were:**
    - The holds stay as played: palm to palm, no turn.
    - Her arms' frames past the line wait for the arm-path work (production log 201's step 2), with the roll kept for later.
    - The rest of M5 goes on.
  - Giving up the turn on some holds (decisions 224) isn't offered on its own. The roll fails the fit on every development pair, so keeping the turn only on some holds would still need the first option's named faults there.
- **The rig waits for the answer.**

**Kept:** decisions 218-224. Nothing is installed or shown before the 17-window gate passes.

## 226. 2026-12-19 — The roll is stage 6's run of record, with its contact faults on turned frames named; it goes on all 17 windows once Twelve Months is idle (agent, from human interventions 98; for M5)

Decisions 218-225; human interventions 91, 98.

**Why:** the human chose "Keep the roll, faults named" (human interventions 98). The roll (E27a) halves E25n's contact faults on the seven development pairs, and no seat tried in stage 6 sits cleanly (decisions 224-225). The brief puts injury first and lets merged hands stand.

**Rulings:**
- **E27a (`cfg/XG6E27a.json`, code `fz6_e27`) is stage 6's run of record,** in place of E25n.
  - E27b and E27c stay off (decisions 225).
- **Decisions 223's bar, amended for turned frames:**
  - On turned frames, the roll's contact faults are counted per hold and named, not gated:
    - sandwiched;
    - index over;
    - new fails;
    - no way out;
    - presses past 3 mm, with the deepest.
  - No later change may add to them. Every fix is gated against E27a's own counts, pair by pair.
  - The human judges them by eye in clips before any install.
  - Palm-to-palm frames keep the strict rules and XG's counts (human interventions 55-56, 91). Nobody grabs, anywhere.
  - Her arms: no frame past the line that XG doesn't have, beyond the 14 ranges of production log 210.
    - The roll's w follow0 Right 1068-1071 and a follow3 Right 1820 are fixed, or brought to the human as faults if they can't be.
  - His arms: XG's, but under decisions 222's exception and 223's step rule.
  - No new or growing flip.
  - Null tests exact.
- **Stage 6 step 12 (part 22):**
  1. E27a on all 17 windows, as part 19 surveyed E25n:
     - the runs and the null tests;
     - bakes of every joined hold;
     - the counts per hold against E25n and XG.
  2. Fixes for the arm frames it adds, and for anything else the survey finds over the bar.
  3. Then the clips to the human, with the faults named per clip: beat 84, a class swivel (171), the whip at 203 and a hand-off (179), with half-speed close-ups of the hands.
  - About a day of machine time.
  - B, D and E stay on the list, after the clips.
- **When:** only once Twelve Months' render has finished and the machine has gone idle (human interventions 98). Then the rig is briefed.

**Kept:**
- decisions 218-225;
- the injury line blocks installing;
- beat 60 keeps D29;
- nothing is installed or shown as final before the 17-window gate passes and the human has seen the clips.

## 227. 2026-12-19 — The survey's stops are E25n's own faults; her kinks become named faults; the roll is tried on the run of record's turns (E27e); the gate against E27a is per window (agent, from production log 213; for M5)

Decisions 218-226; human interventions 91, 98.

**Why** (production log 213):
- The survey of E27a on every window stopped on two of the brief's conditions.
  - **A flip grows:** five flips, all E25n's (group B), one of them grown by the roll (follow4 Right 1495, 72 to 78 degrees; XG 67).
  - **Palm-to-palm frames are off XG:** by under 0.62 mm on 275 frames, with XG's contact counts. E25n drifts the same way, to 2.11 mm (group E).
  - The agent's brief was stricter than meant: the palm-to-palm rule is about contact.
- **The null tests are exact, and his arms are XG's.** Her arms: 5603 frames past the line (E25n 5878, XG 8581), with seven new holds past the line outside the 14 ranges.
- **Song-wide, the roll does less than on the seven development pairs.** Over all held frames against E25n: sandwiched a fifth fewer, index over two fifths fewer, new fails an eighth fewer, past 3 mm about the same.
- **E27a's turn scan reads the rolled hand, so its turns differ from E25n's.** That makes the hand-off at 179 much worse (lead6:L/follow1:R sandwiched 31 against 0), and four of the seven new arm holds come from it.
- **Her kinks are mostly the turn's:** E25n 472 new against XG, E27a 504 (the agent's count). They weren't on the gate's tables. Part 21's kink check read only the leads.

**Rulings:**
- **Part 22 is accepted.**
- **Palm-to-palm frames pass when their contact counts are XG's.** Joint drift under 1 mm is named with E.
- **Flips gate against E25n.** XG's are named under B.
- **Her kinks are named per clip and reported against XG and E25n on every gate.** Fixing them is B's, after the clips.
- **E27e: E27a with the turn's scan reading the unrolled hand.** The roll is played on the played hand only, so the turns are E25n's.
  - **Development on eight windows:** w, a, b, t22, t171, t179, z and v. These hold the new arm frames or the clips.
  - **Judged against E27a, in order:**
    1. her new arm frames past the line;
    2. contact over all held frames (sandwiched, index over, new fails, past 3 mm), in total and at the hand-off;
    3. kinks.
  - **If E27e is better, it is surveyed on the other windows and becomes the run of record.**
  - **Then E28** (the roll cut, 2 h of machine time) on the arm frames left, then the clips with every named fault.
- **The gate against E27a is per window, not per pair** (amending decisions 226):
  - A run passes if no window's totals over all held frames (sandwiched, index over, new fails, past 3 mm) exceed E27a's.
  - Any pair over E27a's is named with its frames.
  - This is because a change of turn plan moves faults between pairs.

**Kept:**
- decisions 218-226;
- the roll, the human's choice (human interventions 98);
- palm-to-palm strict on contact, and nobody grabs;
- the injury line blocks the install;
- nothing installed before the human has seen the clips.

## 228. 2026-12-19 — The roll rides the run of record's turns (E27f), with the roll cut on its five arm frames (E28) as the run of record; the injury line outranks the contact gate; her wrung wrist at 171 blocks the install, and a wrist-twist check comes next (agent, from production log 214; for M5)

Decisions 218-227; human interventions 91, 98.

**Why** (production log 214):
- **E27e as ordered can't give E25n's turns.** The turn's plan and its scan read her arm as played, and the roll changes it. The rig's E27f reads E25n's turns from E25n's own table and rolls the played hand. Its turns are E25n's on every frame: by the table, and by the agent's check of the hands' orientation.
- **E27f against E27a:**
  - her new arm frames: 5 against 11;
  - song-wide: sandwiched 1303 against 1333, new fails 1328 against 1512, past 3 mm 1808 against 2063, kinks 441 against 500;
  - index over 1267 against 903.
  - It fails decisions 227's per-window contact gate against E27a in 13 of 16 windows.
- **E28 (E27f with the roll cut on those five frames) has no new arm frame.** It adds contact faults at the cuts, a frame or two per count in four pairs, the deepest 8.38 mm at t179 3623. It also adds three elbow kinks.
- **By eye, at t171 lead5/follow0 3585-3590, her wrist is wrung to a thin twisted neck.**
  - It is the same turn as E25n's and E16's and E17's (12 December), unnamed until now.
  - The injury check reads those frames as clear, where XG's arm is past the line. Her shoulder's rotation jumps by up to 80 degrees from frame to frame there.

**Rulings:**
- **Part 23 is accepted, with the E27f deviation.** Installing it takes E25n's run of the same frames first.
- **The injury line comes first.**
  - Decisions 227 ordered the tests (her new arm frames, then contact, then kinks) and also made the per-window contact totals a pass/fail.
  - Where the two disagree, the arm frames decide: the brief puts injury before uncanny, and human interventions 98 names turned-frame contact faults rather than gating them.
  - The per-window gate stays as the list of pairs whose faults are named.
- **E28 is the run of record.**
  - It is the only run with no new frame past the line, which the install needs.
  - Its added contact frames (a 1827-1830, b 2738 and 2755-2756, t179 3609 and 3623, z 1726-1727) and its three elbow kinks are named. The human sees them in clips before any install.
  - The rig put E27f against E28 to the human; under these rules it isn't open, and the human can overturn it.
- **The wrung wrist blocks the install** (group B), as follow0 3594-3605 beside it does. Frames the injury check calls clear aren't proven safe until the wrist's twist is checked too.
- **Step 14:**
  1. a check of the twist at her wrist, per frame and arm, calibrated by eye at t171 3580-3592, on XG, E25n and E28 in every window, with frame sheets of the worst;
  2. the frame-to-frame jumps of her shoulder's rotation, on the same runs;
  3. the wrist's cause in the figure kit, and a time-boxed fix in the skin that moves no joint (null tests and every gate held);
  4. clips of E28's cuts beside E27f.
  - Then B: the wrists, kinks, flips and follow0 3594-3605.

**Kept:**
- decisions 218-227, but for the per-window gate's role;
- the roll, the human's choice (human interventions 98);
- palm-to-palm strict on contact, and nobody grabs;
- the injury line blocks the install;
- nothing installed before the human has seen the clips.

## 229. 2026-12-20 — A wrist twisted over 90 degrees counts as injury beside the injury line; the roll over 60 degrees moves into the forearm (W14c) on the run of record song-wide (E29), its contact changes named; the elbow is checked next (agent, from production log 215; for M5)

Decisions 218-228; human interventions 91, 98.

**Why** (production log 215):
- **The wrist-twist check, set by eye at t171 follow0 Right:** plain at -63 and -72 degrees, a thin neck from -92, wrung at -130 to -145. At 90 degrees, her wrist is wrung on 505 frames of the run of record (E25n 516, XG 76), 480 of them where XG's isn't.
  - Of the 2781 frames the turn takes off the injury line, 194 are wrung instead (7.0%). So stage 6's arm gains mostly stand, but not all of them.
  - His wrists are wrung on 147 frames in every run, all of them XG's own: the dance as played has them.
  - The agent's re-count, with the twist measured another way, gives every number the same.
- **The cause:** the turn is played on her hand's bone alone, so the hand rolls about its length against the forearm, up to 180 degrees. The kit has no twist bones, so the wrist's skin pinches (the "candy wrapper"). Joints are heads and tails only, so the injury check can't see it.
- **The fix (W14c), tried at t171:** wherever a hand's twist is over 60 degrees, the excess goes into the forearm about its own length, and the hand's matrix is put back.
  - No joint moves past float rounding (0.0005 mm), and gate16 and kink16 are unchanged. Only the forearm's and hand's bases change.
  - By eye the wrung neck is gone at 3585-3598.
  - At t171 her forearms twist less after, not more (over 150 degrees on 73 arm-frames, against 119), and none passes 90 where it wasn't.
  - One contact count moves: t171 lead0:L/follow2:R 3494 reads past 3 mm (17.76 mm on the hand cut, 1.27 mm on the arm skin, 0 before).
- **The step's stop rule fired on that count.** The rule (every gate number unchanged) was the agent's, and stricter than decisions 228, which made contact on turned frames a named fault.

**Rulings:**
- **Part 24 is accepted.**
- **A hand twisted about its length against the forearm by more than 90 degrees reads as wrung,** and it counts as injury beside the injury line: it blocks the install, his as hers. The counts at 60, 75 and 120 go beside it.
- **W14c goes on the run of record, song-wide, as E29** (E28 on a, b, t179 and z, E27f elsewhere, then W14c with its line at 60).
  - Its null is W14c on XG's null run.
  - It must move no joint past 0.001 mm and leave the injury line, kinks, flips and his moves exactly as they are.
  - Contact it moves is named, not gated (decisions 228): read on the hand cut as always, with the arm skin beside it, so a reading the cut's cap makes is named as one.
  - Comparisons stay against XG as played.
- **Shoulder jumps** (over 30 degrees a frame) are named faults, like kinks, and are looked at in clips.
- **Step 15:**
  1. E29 and its null on all 17 windows, with the joint gates;
  2. the wrist count after;
  3. the forearm's twist at the elbow on XG, E28 and E29, with sheets of the worst elbows by eye;
  4. contact on every changed frame, hand cut and arm skin;
  5. clips, fixed beside unfixed, of the worst wrung frames (t179 follow5 3700-3722, b 2740-2750) and of t171 3494, and of the largest new shoulder jumps (t179 follow1 3678-3692).

**Kept:**
- decisions 218-228;
- the roll, the human's choice (human interventions 98), and E28's roll cut;
- the injury line first;
- palm-to-palm strict on contact, and nobody grabs;
- nothing installed before the human has seen the clips.

## 230. 2026-12-21 — Step 15 drives to a candidate re-render of the whole animatic, for the human's review: the class re-solved in each shot from round 42's frozen code with stage 6's turn and the wrist fix built in (E29), everything else as installed; faults named on the way, not stops (agent, from human interventions 100; for M5)

Decisions 218-229; human interventions 94, 98, 100.

**Why:**
- The human asked for a full video to judge, even if the work gets stuck (human interventions 100).
- Round 42's plan put the full re-render at the end: the rest of the class's fixes, the crowd's tables, the freeze, the whole solve and its gate, then the install and re-pin. That is about 5-7 working days (production log 201, section 5), and stage 6 alone has run since 11 December.
- The animatic re-solves the class inside each class shot, from rig code pinned into `scratch/m5_animatic/pinroot` (`config/m5_animatic.json` `rig_pin`). The crowd, the clones and solve D come from their installed solves. So a second pin with round 42's code renders the class's shots without installing anything.

**Rulings:**
- **Step 15 is the candidate render.**
  - **What changes:** only the class. It is solved in each class shot from a frozen copy of round 42's code and a config of record, carrying stage 6's turn as built: E28, the roll on E25n's turns with its cuts, plus W14c, the wrist's roll over 60 degrees moved into the forearm, built into the hold solve. This is E29.
  - **What stays as installed:** the crowd, the clones, solve D and its variants, the scenes, and every shot without the class (reused unchanged).
  - **Untouched:** the installed animatic (`renders/m5/animatic`), `renders/m3/dance`, `config/`, the pin and every tracked script. The candidate gets its own pin folder, its own copy of the animatic's config and its own output folder (`renders/m5/candidate_r42`).
  - **The deliverable:** the four slices and one whole video with the draft's audio, a contact sheet, and a list of named faults by shot and time.
- **A ladder, so the render happens:**
  - **E29** if it matches E28 with W14c applied after the solve on the 17 windows: at most 0.001 mm, with the same joint gates, and every hand twist at most 60;
  - else **E28 with W14c applied to each shot's poses** after the solve, if the pipeline allows it;
  - else **E28,** its wrung wrists named;
  - else **round 42's base (XG), with no turn.**
  - The render goes ahead on the highest rung that holds.
- **Faults are named, not stops,** on the way to the render. These include the injury line, wrung wrists, elbows, kinks, shoulder jumps and contact. The hard stops are other projects, disk, the limits, and a broken null test with no rung below it.
- **Lighter gates for a candidate:**
  - the 17 windows' joint gates and the wrist count for E29;
  - a whole-song census of the class from the candidate's own joints: the injury line, the wrist's and the elbow's twist, and kinks. No contact bakes.
- **The choices due before the real re-render stay as installed for the candidate:** the rings (D149), the thumb stand-in (D142-143), the held re-renders and stale shots, and the prelude (D141). The real re-render comes after the human's review.
- **Decisions 229's step 15** (the contact bakes on E29's changed frames, the elbow sheets and the window clips) waits. The census and the full video take the elbow's place for now.

**Kept:**
- decisions 218-229;
- the injury line and the wrist line block the install, not the candidate;
- nothing installed before the human has seen the video;
- palm-to-palm strict, nobody grabs;
- power logged on every heavy run (human interventions 94).

## 231. 2026-12-21 — The candidate re-render goes to the human as it is, with its faults named; the stale and held shots read; a memory budget for render Blenders (agent, from production log 216; for M5)

Decisions 218, 229, 230; human interventions 91, 94, 100.

**Why:**
- Step 15 delivered what decisions 230 set out: the class solved on E29 (rung 1 held, matching the fix after the solve to 0.0005 mm), replayed exactly in all 54 class shots, and one whole video on the draft wav, in sync, with a fault list (production log 216).
- By eye the turn reads as a hold let go wherever the camera is close on the hands (S4.2 worst, then S3.2, S2.8, S2.7, S6.4, S5.8/S5.8a). The mid and wide shots look as installed. Nothing reads as a wound.
- Whether the turn as built is the direction is the human's call, from the video.
- Wave 3 ran four render Blenders at once under a rule set for solves. Available memory fell to 3.1 GB, and the 12 GiB cap on each process stopped 11 shots before the machine ran out. The re-runs, alone, peaked at 8.7-11.3 GiB each.

**Rulings:**
- **Parts 25-28 are accepted.**
- **The candidate goes to the human as it is:** renders/m5/candidate_r42/m5_candidate_whole.mp4.
  - It goes with the rig's fault list.
  - It names one change the list doesn't: in S3.2 at 00:42.01 the follower has her back to the camera mid-turn, from rotation 1's re-timed tuck (round 42's stage 4b), not a fault.
  - The camera changes are named too.
  - Nothing is installed.
- **Decisions 230's "stale shots stay as installed" held in effect.** S2.6, S7.4, S7.6 and the three inserts were re-rendered as class shots with their unchanged camera files. Five are pixel-identical to their installed renders; S7.6 differs only in the class out of focus behind her.
- **The ninth camera pass's held re-renders** (D142-143: S4.7, S4.7b, S6.8a, S6.9) render in the candidate from their newer camera files, because the shot script reads the live ones.
  - S4.7 and S4.7b go from 97.4 to 60 mm, the couple smaller and low in frame. The S6.8a/S6.9 cut moves 4 frames earlier.
  - These are named as camera changes for the human, not class changes.
- **The thumb stand-in stays off,** as installed (decisions 230). My 15:58 message said otherwise and was reversed before any render.
- **A memory budget for render Blenders:**
  - Class-shot renders run at most 2 at once, each under a 16 GiB `ulimit -v`, with at least 20 GB available before each launch.
  - Solves stay at 4 at once under 12 GiB.
  - Every queue names which kind it runs.
- **The cache:** the two plan files the candidate's scene solves wrote into the repo's cache/dance_plan were new keys, not overwrites. They are moved to the candidate's own cache. Any later candidate run checks cache/ before and after.
- **What waits for the human's answer:** the real re-render and its install; decisions 229's contact bakes and elbow sheets, held by decisions 230; and the deferred questions. The rig is stopped.

**Kept:**
- decisions 218-230;
- the injury line and the wrist line block the install, not the candidate;
- nothing installed before the human has seen the video;
- palm-to-palm strict, nobody grabs;
- power logged on every heavy run (human interventions 94).

## 232. 2026-12-21 — Step 16 tries all five strategies as a second candidate of the whole video: the tuck memory reset, the elbow before the turn, the tuck leads' palms brought together, a check on the couple the camera is on, and the close-ups re-aimed with stiff hands relaxed; most of it as edits to the saved poses (agent, from human interventions 102 and production log 217; for M5)

Decisions 218, 226-231; human interventions 43, 48, 54, 60, 87, 90, 91, 98, 100, 102.

**Why:**
- The human said to try all of the suggestions, once Ignore All is idle.
- Production log 217 found that the closest shots' open hands don't come from the turn, and that an elbow swing with the hold kept leaves fewer frames past the injury line than the turn in a stick-figure test.
- The candidate's renders replay each span's saved bones exactly (production log 216, part 25). An edit that keeps the joints consistent can be made on the saved poses and rendered, with no re-solve.

**Read before the step (text and the saved hold records only):**
- **The bug has two places.** `next_settle_by_key` has keys for Lead 2 and follow3's tucks at beats 60 and 84 only. The held-off weight ("nset 0.00") is on 1182-1187 in rotation 1 (S3.2, as Lead 2 takes her hand) and 1424-1665 in chorus 1, in XG and E29 alike. Each run starts at the couple's first frame and ends where that tuck's own hold starts, as the code says it would. No other span has it.
- **The fix is one line:** `_ht_eg_last` is dropped for the couple at a new pass, in the block that already drops four other per-pass memories (dance.py 4938-4947). The memory's only other reader wants a tuck played the frame before, so nothing else should move.

**Rulings:**
- **The base is XG's spans,** with chorus 1 and rotation 1 re-solved on the fix. The turn is no longer the base.
- **The elbow comes first.** Her hand stays in the hold, and her elbow swings about the shoulder-wrist line.
  - Each run takes the elbow unless the turn leaves fewer frames past the injury line.
  - Where the turn wins, that run is E29's as it stands (human interventions 91, 98).
  - The beat 84 tuck is the one known case. This takes the turn off most of the frames human interventions 90 gave it, which the human's yes in 102 covers.
- **The palms in the tuck leads:** both hands upright, palm to palm, meeting at one contact, with both arms solved from it.
  - It covers the lead and the part of the exit where she faces him.
  - The spin itself stays parked (human interventions 87), as played.
  - The couple on camera comes first (S2.7, S2.8, S3.2), then the class if it holds.
- **The check on the couple on camera** measures contact outright in every rendered frame, not against a base. Each rendered span is also compared with its gated windows.
- **The cameras:** S6.4 and S5.8a (and S4.2 if its hands move) are re-aimed from the new hands by the camera plan's own tool, into a snapshot for the candidate. Lens, move and timing are kept.
- **Relaxed hands** are for hands outside the hold tables only (her spread hand on his back in S2.5). The hold's fingers stay mostly flat with the thumb up (human interventions 54).
- **The order:** clips of S4.2, S2.7, S2.8 and S3.2 first, before and after, sent to the human as progress. The work then goes on to the whole video without waiting for an answer.
- **An idea that fails is dropped from the candidate and named.** It doesn't stop the others.

**Kept:**
- the injury line and the wrist line block the install, not the candidate;
- nothing installed before the human has seen the video;
- palm to palm strict, nobody grabs, never sandwiched;
- D29 at beat 60;
- power logged on every heavy run (human interventions 94), and decisions 231's memory budget.

## 233. 2026-12-22 — Step 16 runs on `kepler`: its solve is this machine's to the last digit and its render matches; this machine only copies and edits files while Ignore All has it (agent, from human interventions 103; for M5)

Decisions 231, 232; human interventions 94, 102, 103.

**Tested before relying on it:**
- **The machine:** an i7-5820K (6 cores, 12 threads), 30 GB of memory, a GTX 970 with 4 GB, 116 GB free, idle.
- **Its own Blender is 5.3.1.** Ours is 5.2.6, so a copy of our build runs from the project's folder there. The scripts' fixed paths are mapped with bubblewrap (`kx`). Nothing was installed or changed outside that folder.
- **The replay:** the first candidate's saved poses, 0.0000000 off.
- **The solver:** rotation 1 on XG's code and config, unchanged, against this machine's solve: 0.00000 mm on all 15 dancers over 358 frames. 1541 s there, 639 s here.
- **The render:** S4.2's frame 1550 differs by at most 10 of 255 in any pixel, 0.015 on average, and looks the same by eye. 16 s a frame there against about 2.4 here. It fills the card (3.9 of 4 GB). I had expected it not to fit, since one shot took 8.7 GB here.
- **Power** (GPU only; `kepler` has no UPS):
  - `k_r42s6_test`: Power, whole run: 206 s; GPU 2.244 Wh, mean 39.1 W, peak 95.43 W, peak 4027.0 MiB; no UPS readings.
  - `k_r42s6_test2`: 67 s, stopped on a missing table. Power, whole run: 67 s; GPU 0.488 Wh, mean 26.4 W, peak 45.71 W, peak 266.0 MiB; no UPS readings.
  - `k_r42s6_test3`: Power, whole run: 1549 s; GPU 10.378 Wh, mean 24.1 W, peak 45.03 W, peak 268.0 MiB; no UPS readings.

**Rulings:**
- **Decisions 232's step runs on `kepler`,** in decisions 232's order. The first clips come first.
- **Results come back here as each item finishes,** and count only once they are here.
- **Limits there:** at most 3 solves at once and one render at a time. Nothing outside `~/Projects/sugar-push`, no sudo. The private photo folders and the git history never go; the copying script refuses them.
- **This machine** does light copying and file edits only while Ignore All has it. If it comes free, the renders are split between the two, since they match. All 54 shots take about 20 h on `kepler` alone.
- **Scripts:** `scratch/m5_review/r42_s8/` (`k.sh`, `kx`, `kepler_push.sh`, `kdeps.py`, `cmpk.py`).

## 234. 2026-12-22 — No arm runs through another arm: a signed check on every couple, the upright tuck lead with wrists apart, and the installed arms back for the spin and the let-go in S2.7 and S2.8 (agent, from human interventions 104; for M5)

Decisions 232, 233; human interventions 48, 87, 102, 104.

**What the human saw:** in step 16's S2.7 clip his left forearm runs through her right one. The agent had passed the clip.

**Found** (`scratch/m5_review/r42_s8/armx.py`, `armscan.py`, `tuckbody.py`):
- **S2.7 and S2.8, 989-1050:** 7.0 cm of overlap at 1045. The first candidate has it from 1003; the installed version has none.
- **S3.2, 1278-1283:** his elbow goes through her sleeve, 6.6 cm, in both candidates.
- **S2.5, 842-875:** 4.3 cm, up from 2.3, from the elbow swing of decisions 232.
- **Behind them:** about 17 runs of 3-5 cm in the class.
- **Why it got through:** the clearance rule only stopped an edit from bringing arms closer than they already were, so an overlap in the pose passed. No check looked for arms inside arms. The palm check measured the palm centres, and the heels of the hands were inside each other.

**Rulings:**
- **The check is signed** (sleeve radii from each dancer's own mesh) and is a hard limit in every pose edit, above the injury line. The pass line is no overlap over 1 cm for a couple on camera beyond the installed version's own, and none over 3 cm behind them.
- **The tuck's lead stays upright** (human interventions 48), with the fingers and upper palms meeting and the wrists at least 7 cm apart.
- **The spin and the let-go in S2.7 and S2.8 go back to the installed arms,** which human interventions 87 kept as played. The bodies nearly match there. This also removes the 42 cm jump at 1076.
- **S3.2 and the class** get an elbow swing with the hands kept. What can't be cleared is named.
- **No clip goes to the human** without this scan and a look at both arms, not only the hands.
- **The song-wide passes wait** until S2.7, S2.8 and S3.2 have been redone and looked at.

## 235. 2026-12-22 — S3.2: the hold at beat 60 can't be cleared of the arm overlap, so the second candidate plays the installed passage there, bodies included; D29 is kept to go back in (agent, from human interventions 104; for M5)

Decisions 215, 232, 234; human interventions 80, 87, 104.

**Why:**
- In D29, the hold parked at beat 60, his left forearm goes through her right arm on 1278-1283, up to 6.6 cm. That is D29's own; no later change made it.
- The rig made four searches (path, envelope, wrists opened 15 degrees, both). The best leaves whole frames under 1 cm, but the arms change sides inside one frame: 6.6-7.3 cm deep between frames, with her elbow moving 13-27 cm in that frame. The rig stopped at the agent's two-hour limit.

**Found** (`scratch/m5_review/r42_s8/chkS32.py`, `chkS32b.py`):
- The installed version has no overlap over 0.3 cm on 1236-1311.
- Its arms don't fit the new bodies: 6.6 cm of overlap at 1277. D29 turns her earlier, with her shoulders up to about 36 cm away.
- The two versions' bodies match to about 1 cm at 1248 and 3 cm at 1299.

**Rulings:**
- **The second candidate plays the installed passage** for lead2 and follow3, both dancers whole, about 1249-1299, eased at both ends with the joined hands moving as one piece.
- **This departs from human interventions 87,** where the human chose to keep D29 at beat 60 with its faults named. It applies to this candidate only and nothing is installed. The human is told with the clip, and D29 goes back in if they want it.
- **What it may cost:** D29 had no arm past the injury line on 1235-1320. The installed passage's count is reported beside it.
- **Decisions 234's wait is narrowed:** the song-wide pose edits may start once S3.2's poses pass. No class shot is rendered from them until S2.7, S2.8 and S3.2 have been looked at.

## 236. 2026-12-23 — The jitter in the hands at 2:10: every let-go and catch becomes one finger movement; S6.8a first, then the same fault wherever the camera is on the couple (agent, from human interventions 105; for M5)

Decisions 232-235; human interventions 54-56, 103, 105.

**Why:** the human sees jitter in the hands around 2:10 (S6.8a, 3842-3938). Measured on the frozen poses (`handjit.py`, `fingerjit.py`, `curlcols.py` in `scratch/m5_review/r42_s8/`):
- The fingers don't hold still or make one movement at a let-go; they go out and back:
  - her left: bent 97 degrees, opens to 48 on 3886-3893, curls again to 70 by 3906, opens again;
  - his right: ring finger 66, curls to 88 on 3903-3907, back to 72 by 3914;
  - her right: 103, opens to 57 on 3910-3916, curls again to 88 by 3922;
  - his left: middle and ring finger curl from 73 to 128 on 3920-3926.
- His right wrist bobs by 1-3 cm on 3903-3918, and her left hand's turn jerks by 14.6 degrees at 3914-3915 (the installed has that jerk too).
- The installed fingers keep one shape through all of it. The first candidate has the same flutter, so it is round 42's release and catch, not step 16's.
- **Song-wide,** the main couple has about 48 such runs of 15 px or more, in about 20 shots, that the installed doesn't have. The largest are in the dark close-up S5.8a.
- **Why it got through:** the checks read wrists, elbows, whole-hand flips and the fingertips of the four hands G11b changed. None compared the fingers' own movement with the installed. The rig's list named "hold transitions left" and I didn't look at them as movement.

**Rulings:**
- **One movement per let-go or catch:** each finger goes from the hold's shape to the next shape once, eased, without coming back. The hold itself (human interventions 54-56) doesn't change, and neither do arms or bodies, apart from the wrist bob.
- **S6.8a first,** then a before/after clip to the human. The other shots follow as patches of the changed frames only, the couple on camera first.
- **On `kepler`** (human interventions 103), under the same limits. `badframes.py` on every patch.
- **Nothing is installed.** The human hasn't answered the two questions of production log 219.


## 237. 2026-12-24 — Hand jitter: the fingers' rules after step C, a wrist pass over the saved poses (G13), and what may stay; the hold table's feedback must be fixed before the real re-render (agent, from human interventions 105; for M5)

Decisions 236; human interventions 54-56, 105.

**Why:** two things came out after decisions 236.
- A finger change that goes one way can still snap: the first song-wide set (G12m) moved some fingers their whole way in one frame. My brief had let that through.
- The wrists shake as well. On S6.4 and S6.8 (just before 2:10) the joined hands go up and down by about half a centimetre nearly every frame, and in S5.8a, S2.7, S5.1, S4.6 and S4.2 they jerk by 2-3 cm in one frame. Every version since the first candidate has it; the installed doesn't.

**Rulings:**
- **Fingers:** a change takes at least 8 frames, and no finger goes a different way from its neighbours. A finger may go up to 4 px on screen deeper than the old limit, never more than 10 mm: smooth movement is worth more than depth nobody sees.
- **Wrists:** her hand and his move as one piece, smoothed towards the installed's path. The hold's shape and its touching points stay.
- **G13 is the pose set of the third candidate.** It keeps S6.8a's let-go (G12b) and the finger pass (G12n).
- **Accepted as it is:** the wobble left in S5.8a (2952-2965) and S2.7 (979-994), where smoothing more would push fingers into hands; 17 finger-frames up to 2.6 mm over the limit; S6.9's arm overlap 0.05 cm larger on 9 frames; the hand lifts of 2.5-2.7 cm in S6.9 and S7.2; S4.5's larger one, hidden behind her back.
- **Before the real re-render,** the solver's hold table must be fixed (its slope feedback, `gain_m_per_deg` 0.004, overshoots and swings at the frame rate). The wrist pass only repairs the saved poses; a new solve would bring the shake back.
- **From here on,** every pose set gets the finger and wrist movement scans (`fingerjit.py`, `fingodd.py`, `wristjit.py`) before any render, and every rendered hand shot is measured in the pictures (`pixshake.py`). Still pictures can't show a shake.
- **Nothing is installed.**

## 238. 2026-12-24 — The third candidate goes in; the last part of the song gets the hold too, then a closer one that can merge, and the freeze a camera that shows the hands (agent, from human interventions 106; for M5)

Decisions 40, 42, 235-237; human interventions 54-59, 106.

**Why the end is wrong** (`endgap.py`, `scratch/m5_review/r42_s10/`):
- Round 42's hold covers 322-4466 (S1.4 to S7.6). The clone floor (4467-5346, S8.1 to S9.8) and the last section (6270-7343, S11.1 to S12.3) still have round 41's grip: his fist, her fingers hanging over it.
- There, at most one or two of her fingers come within 1.6 cm of his hand, bone to bone, and on many frames none. In chorus 2 as fixed, two or three do on each hand.
- The merged clasp of decisions 38-40 joins the hands' own meshes where they touch. With one touching point it can only make a thin bridge.
- **S12.3 doesn't show the hands at all:** her back covers them, for the 8.8 s that are meant to show "her hand fused to whoever is there". Decisions 40 asked for a frame where the hands read.

**Rulings:**
- **Installed:** the third candidate's class shots and its poses (spans_G13), S3.2's spin with them. What they replace goes to `archive/`. Decisions 235's "D29 is kept to go back in" ends.
- **Step 18, part one:** the main couple and the clone couple get the open hold of human interventions 54-56 in both windows, from chorus 2's own hold where it fits, on the saved poses, under decisions 236-237's rules (one movement per let-go, no shake, no arm through an arm).
- **Step 18, part two, the merge:** where the cut list fuses the hands (S9.8, S11.1-S11.3, S12.2a, S12.3) her hand settles further into his: her fingers lie along his fingers and palm, so the two meshes meet over an area and can be grown together. It grows from S9.8 to S12.3, the peak. Never a grab, and never her hand between two parts of his (human interventions 56): the merge is in the skin, not the grip. Nothing that reads as a wound.
- **The merged clasp is shown before the shots are made:** stills of S9.8, S11.3, S12.2a and S12.3 with and without the merged skin go to the human first.
- **S12.3 gets a camera that shows the hands,** with the lit window across the street still in the frame.
- **On `kepler`,** under decisions 233's limits. Whether the generator keeps the merge can only be tested on this machine's GPU; one or two stills, when it is free.

## 239. 2026-12-24 — The end's hands: one hold for both windows, a merged skin that grows to the last shot, S12.2a brighter, a new camera for the freeze, and which shots are rendered again (agent, from human interventions 106; for M5)

Decisions 38-42, 97, 238; human interventions 54-56, 106. Stills and drafts only: nothing whole is rendered, nothing is installed, and the human's go is asked for.

**Why the merged skin had to be rebuilt:** `m4_stage.py`'s fuse_group puts one ball on every mesh vertex. On a palm the vertices are further apart than the balls are wide, so the join came out as rows of pits that read as stitches, on a mitten of one pale tone.

**Rulings:**
- **The merge** (`skin18.py`): each hand becomes a distance field on a 0.75 mm grid; his and hers are joined by a smooth minimum of width k, and nothing else is touched. Each hand keeps its own texture, and colours mix only across the web. `m4_stage.py` stays as it is.
- **How strong, by shot.** "Dial" is how far her hand settles into his (0 the plain hold, 1 the closest):

  | Shot | Dial | k (mm) | Also |
  |---|---|---|---|
  | S9.8, "nobody let go" | 0.8 | 15 | the sliver light moved with the pair, softer; no patch shadow |
  | S11.1-S11.3 | 0.8 | 10 | |
  | S12.2a | 1 | 15 | smoothed shading, the whole shot +1.0 EV |
  | S12.3 | 1 | 15 | smoothed shading, a 6 W fill on his face |

  S9.8 was planned fainter (k 6), but from its side nothing below 15 shows as a merge.
- **S12.2a is one stop brighter.** It was the darkest shot of the section (mean 9.5 of 255, its neighbours 15 to 25), and the merge couldn't be seen. A light on the hands alone was tried and made them glow against black cuffs.
- **S12.3's camera** (`cam18_S12.3_A6b.json`) starts exactly on S12.2a's last frame, rises and swings round while the lens opens from 96.7 to 28 mm over about four seconds, and ends on his face, the joined hands and about 40 % of the lit window. Her face and the whole window can't both be had with the hands; her face isn't needed at the end.
- **The index finger** (human interventions 55-56): it counts as over her hand when both the middle of its last bone and its tip are more than 5 mm inside her hand's outline on the back side. The tip alone, along her hand's edge, is beside it, not over it. By that rule spans_G13 stays, except a blurred couple behind the focus in S2.5 (780-878) and six short spots, listed below.
- **His index goes under her hand** where it failed (S11.3, and k0, k4 and k6 in the montage).
- **Nothing on a hand may read as a mark.** Two did, and both were shadow, not damage: the lead's fingertips seen through her thumb web in S11.6a (her thumb closed), and his fingers' shadow on the back of her hand in S11.2 (kept: in the real grade it is a soft edge; her thumb no longer crosses his).
- **S9.9 loses her lit hand.** The new hold is below the frame. The cut list asks for darkness and the phone's glow on her face, and the old hand read as a claw. The camera stays.
- **Crowd copies count.** They take their hands from the clone couple, and some are close (S11.3 4.6 px/cm on one frame, S9.7 2.6, S8.3 2.5, S9.2 1.9). From here on the hand checks cover them wherever one shows at 1.5 px/cm or more.
- **Rendered again: 25 runs, 17,545 s, 4 h 52 min on `kepler`** (production log 222, part 49), the wide shots included, so the whole ending has one hold. As installed: S8.3a, S11.6, S11.8, S11.8a, and the shots without dancers.

**For the real re-render,** beside decisions 237's hold table: S2.5 780-878 (lead4/follow4) and 870-871, S2.1 401, S3.2a 1330-1353, S4.6 1878-1880, S5.8a 2963-2967, S6.4 3489 (lead0/follow2), S8.4 4850-4851; S7.3-S7.6's right/left pair; S4.1's drawn line. S11.6 is still the 11-29 paper stand-in while the config names a newer camera.
**Still to test:** whether the generator keeps the merge, on one or two stills, when this machine's GPU is free.

## 240. S12.1's camera goes to the human; a shot's camera file is compared before it is called "as installed" (2026-12-24)

- **S12.1:** decisions 143 chose a new camera (candidate A) because the old one reads as a kiss on the head and then his back hides her. The animatic was never rendered through it, so the human has only seen the old view. The end's re-render picked it up by itself. The yes in human interventions 107 was for the hands, not for a camera, so the fourth candidate keeps the old view, and the human gets both side by side. **My recommendation: the new one.** Her figure is clear from the first frame, and his face is in the picture; the hands are smaller in it, but S12.2 and S12.2a show them right after.
- **Rule:** a re-render lists a shot's camera as unchanged only if its file's sha256 matches the one in the installed `shot.json`. Of this render's 20 shots, only S12.1's differed. S11.6 has the same gap (decisions 239) and stays as it is.
- **Planned jumps:** the frame check accepts a jump only where the installed shot has the same one at the same frame (S9.5's blackout).
- **"Rotate." in S12.3** is to be moved off him once the camera is approved, in the kit's text layer.

## 241. The new ending installed, S12.1 through decisions 143's camera, "Rotate." at the lower left (2026-12-24)

- **The human's yes** (human interventions 108) covers the 20 shots of production log 223, with S12.1 from `render/S12.1` (the clip's B) in place of `render/S12.1_inst`, which stays where it is.
- **What is installed:** the frames, the edit's files, slices 3 and 4 and the whole video; and what makes them, so that the installed script gives the same picture again: the poses of `rp_X3` for the clone floor, the last section and the montage, the merged skin's settings by shot (decisions 239), S12.2a's exposure, S12.3's camera, light and exposure. As in decisions 238: a replay of the recorded poses, never a new solve; hard links; the old files to `archive/`; every move one line of a list; tested on `kepler` through the installed path before anything moves.
- **The camera plan** needs no change for S12.1: its live file is the one now approved. S12.3's entry gets the new move. S9.8's gets the small turn it was rendered with (2.56 degrees, same place and lens), which keeps the hands where the old pair was.
- **The placed poses** (what the camera plan and the checks read in `renders/m3/dance`) are written again from the recorded poses, and so are the eight solve folders they came from. Otherwise a later re-run would quietly bring the old arms back.
- **The window across the street** (guardrail: lit to the end) is out of frame while S12.3 is close on the hands and comes in during the pull-back. It is lit whenever it is in the picture, the last frame included.
- **"Rotate."** in S12.3 stands at the lower left, on the year stamp's baseline. Four places were tried on frames 7540, 7565 and 7607: the centre crosses his collar, low centre crosses his arm, the upper left covers the lit window while the camera still moves, the left at mid height runs over a clone's back. The other "ROTATE" calls stay centred.

## 242. The merged hands in the generated look: held near the render, cuffs included (2026-12-24)

Production log 225.
- **In every shot with merged hands** (S9.8, S11.1-S11.3, S12.2a, S12.3) the look's keys hold the joined hands near the render. The hold takes in a third of each forearm, so both cuffs are inside it.
- **How near:** S9.8 at local denoise 0.8, with everything outside the hold kept as rendered (black). S12.2a at 0.65; at 0.8 her fingers come back as a separate hand. S11.1-S11.3 and S12.3 start from 0.65 and are tested when the look is made.
- **Smooth skin is accepted there for now.** It suits "generated-video artifacts" (the brief), and the merge matters more than pores. The human may want it more photographic: then a finer pass on the skin alone.
- **Still open:** whether LTX-2.3 carries the merge between keys (video), and the clones' clothes behind them, which the generator changes.

## 243. Fine hands for the close shots, S12.2a first, after the generated still (2026-12-25)

Human interventions 110. The reference is `assets/gen/m5/mergetest/S12.2a_mid65_s134.png` (the still sent to the human).
- **What was wrong in the render:** the bodies are MakeHuman's bare control mesh (faces of 6 to 8 mm on a finger, never subdivided), painted matte with a 2048 px whole-body texture and no light under the skin; and the join's colour changed by distance alone, which left her fingers looking like glass over his.
- **What replaces the merged skin of decisions 239 in this shot** (`scratch/m5_review/r43_hands/hands43.py`, a candidate, not installed):
  - each hand and wrist subdivided three times, the control mesh moved so the smooth surface keeps the fingers' thickness; the body's own hand faces left out under it;
  - the two hands joined as one closed surface from two distance fields (blend 12 mm), the small pits round the join filled (3 mm), never a web to a thumb;
  - creases placed from the skeleton (finger joints, knuckles, three palm lines), shallow and only a little darker. Drawn stronger or wavier they read as ink or as cracks;
  - her colour runs out along her own fingers into his, between her knuckle and the middle joint, as in the reference;
  - skin with light under it, less grey: his palm's red to green ratio 1.57 before, 2.06 now, 1.95 in the reference; a faint fill so that skin facing no light isn't black;
  - the sleeves subdivided at render; their other two hands made the same way.
- **What stays:** the pose, the camera, the lights, everything else in the frame (0.1 to 0.2 levels elsewhere).
- **Not matched to the reference on purpose:** it is up to twice as bright on the hands, which is the generator lighting the scene again. That belongs to the look.
- **If the human takes it:** S12.3 starts on this shot's last frame and must follow, then S9.8 and S11.1-S11.3. S12.2a alone would jump at the cut.

## 244. The hall's surfaces and coats, and the class in the intro (2026-12-25)

Human interventions 112. Measured first, on the installed frames and the hall as built for each year (`scratch/m5_review/r44_geo/`).
- **The sinking dancers:** the class only, 5 of its 7 follows, frames 172 to 321, hips from 0.80 m down to 0.10-0.30 m. By its curves (not traced in the solver), the class's intro solve (rig round 32) heads for a reach it can't make at about 250, the first count, and its hip plan spreads the drop over the seconds before. The crowd's 114 and every other window are clean (no hip under 0.77 of its height). Decisions 141 looked at S1.2 and called the class "small" in it: that was wrong, the drop was there to see.
  - **Fix:** the class holds its waiting pose from frame 170 (nobody has moved by then). It is what round 32 meant: "the class stands at its start pose".
- **The flicker beside the stage:** the stage's side walls ended on the face of the plum stage wall (y 16.0, 6.2 m2), so the two showed through each other in 15 shots, S2.1-S2.3, S3.2 and S6.2 with a moving camera. The stage's lid also stood 0.3 m out into the hall, a dark band over the arch.
  - **Also in the same place, and seen:** the raised floor's edge and the carpet's side (34 shots), the upper blinds and their frames, the upper glass and the wall, the stage steps' edges, the arch's gilt and the wall's edge.
  - **Fix:** each moved 4 mm or more off the other; the stage's walls and lid start inside the stage wall.
- **The coats:** the two others on the stand went through hers and into the wall. They now hang from hooks turned 20 degrees to the wall, narrow and in folds as a coat hangs from its loop, 2.3 cm or more from hers and 4.8 cm from the wall. Hers keeps its front, pocket and envelope; only its back is shallower.
- **A candidate** (`scratch/m5_review/r44_geo/cand/ballroom.py`, `run44.py`) until the human has seen the shots. Then `blender/ballroom.py` and the pinned copies change together, and every shot that sees these surfaces is on the list for the real re-render.

## 245. Her place at the coat stand, and how she holds the coat: S1.3 and S5.2-S5.5 (2026-12-25)

Human interventions 112. With the coats apart (decisions 244), what was left at the stand was the Follow herself. Round 32 put her 42 cm from the pole with her palm on the hook, 18 cm behind the middle of her own coat, so her sleeve and shoulder were in the coat by 3 to 8 cm for as long as she touched it (S1.3 frames 243-285, S5.3-S5.4 frames 2538-2628), and letting go took her forearm down through it.
- **Her place:** 59 cm from the pole instead of 42 (the mark 17 cm further into the room). The door and the walk's other marks stay.
- **Her hold:** by the collar's front, her fingers hooked over the edge (flexed after the solve), in S1.3 and S5.3-S5.4. In S5.3 she holds the coat 27 cm in front of her shoulder, and it hangs clear of her.
- **Letting go:** her hand first comes back in front of her own shoulder, then goes down (S1.3) or on to the door's handle (S5.5). Top speed 1.6 m/s in S1.3 (1.55 as installed) and 2.0 as she steps to the door (the installed scene's fastest hand is 1.85, at frame 2830, where she turns back). Round 32's own limit was 1.3.
- **What still touches:** her fingers in the collar by up to 2 cm (that is the hold), and her sleeve brushing the coat by 1 to 2.5 cm for three or four frames as she steps off.
- **A candidate** (`scratch/m5_review/r44_geo/s13fix.py`, `s13_v6.json` and `door_v4.json`, variant k). If the human takes it, it goes into `config/scenes_rig.json` and `blender/dance_scenes.py`, their pinned copies, and the rig's exports for these two scenes (`renders/m3/dance/door`, `door_s13`).

## 246. The fifth candidate's renders, and the video models tested on S12.2a (2026-12-25)

Human interventions 113 and 114.
- **The renders** (`renders/m5/candidate5/`, on `kepler`): the trial hall of decisions 244 in every one; S5.6 and S5.7 also with decisions 245's place and hold, because the door scene is solved as one. The poses, cameras and lights are the installed ones: every shot's camera file has the same sha256 as in its installed `shot.json`.
  - **S11.5 and S11.6** are still stand-ins. S11.6 is rendered through the view the human has seen; the plan's newer camera (decisions 114 A30, never rendered) goes beside it as a question.
  - **The hands** in S12.3, S9.8 and S11.1-S11.3 are decisions 243's (`scratch/m5_review/r45/hands44.py`), each partner with their own skin tone; the installed skin's lights (S12.3's face fill, S9.8's sliver) stay as they are. In S11.1-S11.3 the hands are about 45 px, so the surface is a step coarser. The sixth partner has bare forearms: the hands take the body's own skin settings, or a seam shows at mid-forearm.
  - S12.2a stays as rendered in production log 226: the cut to S12.3 steps by 0.06 levels.
- **The video models** (`docs/research/video_models_hands.md`): no open model is known to keep hands joined in an impossible way, so three routes are tested on S12.2a's 81 frames with the same words (`scripts/m5/vidtest.py`):
  1. LTX-2.3 with 3DREAL-light: from noise, from the render at sigma 0.909 and 0.725, and with one accepted still held;
  2. Wan 2.2's low-noise model alone from the render at sigma 0.56, 0.68 and 0.80, and 0.80 with the hands held at 0.56. Without the speed LoRA the research names: it wasn't among the downloads the human said yes to;
  3. one accepted still carried through the shot by the render's exact surface points, as a ratio over the render, so highlights move with the light and not with the skin.
- **What counts:** the hands still joined in every frame, no wound-like mark, real skin, steady from frame to frame, in that order.
- **Licences:** Wan 2.2 is Apache 2.0. 3DREAL's page says only "other", so a take from it stays a test until its terms are clear.

## 247. The ending again: a real push in, dancers who run down instead of freezing, and a cut to the wide (2026-12-25)

Human interventions 116 and 117. This replaces the freeze of S12.3 (the brief's "Freeze", decisions 90) and its pull-back (decisions 239).
- **The clock:** from the cut to S12.2a (4:02.0) the dancers slow down along an exponential: about 70 % of their speed after a second, 35 % at 4:04.8 (the old freeze), 12 % on "the hands" (4:08.0), 5 % at the end. They never stop. It spends exactly the 82 frames of solved dancing there are before the old freeze, so no new solve is needed. Everybody slows together, the clones too; the lights and the room don't.
- **The push** (7261-7443, one move over S12.2a and S12.3's first part): the camera itself moves 42 % of the way to the joined hands (2.6 to 1.5 m) and the lens goes from 96.7 to 112 mm, so the hands grow from 22 % of the picture's width to 43 %. It comes to rest on "the hands". It starts exactly on S12.2a's old camera. The f-number goes from 2.8 to 6.3 on the way, or half of the hand would be out of focus that close (9 in the preview: the dancers behind came out too sharp).
- **The cut** is on "don't..." (4:08.1, frame 7444), to the old wide view with the lit window: the old move's last stretch, a slow drift that ends on its old last frame without coming to rest (in the preview both the camera and the dancers had stopped by 4:12, which is a freeze again). "Rotate." (4:11.2) comes three seconds into it.
- **S12.2a and S12.3** keep their IDs and their frames; the cut is inside S12.3.
- **Made by** `scratch/m5_review/r47/cam47.py` (camera files with the scene time in `rig_frames`, `end47.json`) and `run47.py`, on the installed renderer. A candidate until the human has seen it.

## 248. The ending in the lyrics' order: faces, then hands (2026-12-25)

Human interventions 118. This replaces decisions 247's order of shots; its clock, the push in and the end look of the hands stay.
- **The wide first, 4:02.0 to 4:07.2** (frames 7261-7417, S12.2a and the first 2.5 s of S12.3), over both "The faces change": the old pull-back's view walked the other way, from its last frame (both lit windows across the street in the picture) slowly in to the old frame 7524. His face looks into the camera over her shoulder. For the face to be seen: half a stop brighter than the old wide and his face's light doubled (6 to 12 W).
- **The cut is on "the hands"** (4:07.27, frame 7418) to the joined hands, and the push runs through "don't..." to the last frame: 23 to 43 % of the picture's width, slower and slower but never still. "Rotate." (4:11.2) is now over the hands.
- **The clock is unchanged,** so the slowing is seen on the whole room: full speed at 4:02, about 15 % at the cut, 5 % at the end.
- **His face changes in the wide, on every beat:** the cut list's own line for S12.2a ("his face changes on every beat above it"), never made because the shot had no faces in it. Lane 1's lead is dressed as each of the other partners in turn (`stage_cast`: Partners 1, 2, 4 and 5, one of S11's montage, and last the clones' own face, the man the whole crowd behind him is; the woman who leads in the montage was tried there first, but her figure doesn't fit his skeleton and her hair fell over her face), on the same dance and the same hold, so only the person changes. He is himself again for the last half second, because the hands in the close shot are his. Shown to the human beside the plain version, as a choice.
- **What it costs:** the video no longer ends on the lit window across the street. It is lit in the whole wide, and is never seen dark, so the guardrail holds; but the last picture is the hands. The human is told.
- **S12.2a and S12.3** keep their IDs and frames; the cut is inside S12.3, 75 frames in.
- **Made by** `scratch/m5_review/r48/cam48.py` and `run48.py`. A candidate until the human has seen it.

## 249. The changing faces are taken; how they will morph in the generated layer, and what the render gives it (2026-12-25)

Human interventions 119. The second version of decisions 248 is the ending. Later, in the generated layer, one partner turns into the next.
- **It has to be guided.** The video routes that keep the joined hands (production log 229) start from the render and follow it closely. From a hard cut they give a hard cut or a flicker; let off the leash far enough to invent the change themselves, they also separate the hands.
- **The guide is a morph made in the render:**
  - All seven partners are the same body mesh (19,158 points, the same faces and UVs; `scratch/m5_review/r48/topo48.py`), on the same bones, in the same pose. So face, head and hands can go from one to the next point by point, with the skins blended, and nothing slides.
  - Their clothes and hair are different meshes. Where two partners wear the same garment (Partners 1 and 2) it can go the same way; the others need a cross-fade in the render, and there the model has to do the convincing part.
  - One clean generated still per partner, at the middle of his beat, says who is who on both sides of each change.
- **Timing, to try first:** each partner holds for about half of his beat (0.35 s) and turns into the next over the other half, so that the change lands on the beat. All of it in 0.68 s: shorter reads as a cut, longer and no face is ever whole.
- **The joined hands** are held as in the earlier tests; the skin's tone on his side changes with him, the shape doesn't.
- **For now:** each partner is rendered 6 frames past both ends of his beat, on the same camera and pose, so a cross-fade can be tried without another render. The animatic itself keeps the hard change on the beat.
- **Partner 5** has bare forearms, and the fine hands leave a thin line across them (seen in S11.1's test frame), so his beat and S11.1's sixth variant keep the installed merged skin.
- **To test before the look is made:** one change (Partner 1 to 2, then 2 to 4, the harder one) with the cross-fade and with the point-by-point morph.

## 250. The look for the rest of the video: Wan 2.2 started from our own render, recommended (2026-12-27)

Human interventions 120; the test is production log 232. The human hasn't answered yet.
- **Recommended: Wan 2.2's low-noise model from the render at sigma 0.80**, the main couple's hands let in from 0.56. It keeps the cast, the light, the hands and the moves, because every frame has the render under it.
- **Not FLUX.2 with LTX-2.3:** a crisper, brighter picture, but it recasts people and changes clothes, its light wanders, and hands melt in fast moves. It failed the same way in M4 and M5 before.
- **What each cut needs before it is run:**
  - every person who matters described truthfully, in wides too;
  - text and signs kept as rendered;
  - large blurred flat areas held to 0.56, or a pattern grows on them;
  - people who must match one another (the clones) held to 0.68.
- **A cut in two pieces** goes on from the piece before, and the hand-over is let go over three latent frames, not at once.
- **Faults in the render show up as faults in the look.** The smooth suits became see-through cloth and knitwear. The new suit cloth (`suit50.py`) should go into the shots when they are rendered for the final look.
- **Open:** whether the human takes this look; whether the picture should be brighter overall (a grade, no new run); the push in at the end, put off by the human; the morph tests (decisions 249).

## 251. The look after human interventions 123 to 129: what it is made of, and the dance comes first (2026-12-27)

Replaces decisions 250's recommendation. The look the human wants is version g's (production log 233); the movement has to be the recorded dance for everybody in the picture.
- **No CG look in any year.** Later years are to look like an early AI model, with its faults made on purpose (human interventions 124). The generated artifacts of the brief stay; the kit's look doesn't stand for them.
- **The render carries more of it:** path traced, with an old maple dance floor with filled seams, lamps that shape the people, and clothes and hair of their own. Codex's version of the couple is ahead of ours.
- **Movement is measured before anything is sent** (`motion51.py`, `headlock51.py`), against what two clean renders of one dance score. Stills can't show it: the human found it, not the agent.
- **A model that starts from the render at a high sigma makes up its own dance.** It has to be guided by the render on every frame: its grey picture (Wan's VACE model) or its edges (LTX's union control).
- **Open:** Wan guided (our cast, open hands, about 10 minutes a second and a half) or LTX with a still (more real, about 20 seconds, but the hands close and the crowd is the still's); LTX-2.5's Layout to Render; clothes and hair for the crowd; the hands held in LTX; flat shoes on S8.4; whether the full video of 2026-12-26 replaces the current one.
- **Corrected by the human** (human interventions 130): the hands closing into a grip in the sugar push is correct in the dance, and then narrowed (human interventions 131): only at the compression, on count 4. Before and after it the hands are open, and a take that keeps them closed has a fault.

## 252. Layout to Render carries the look, and the hands close on 4 (2026-12-28)

Human interventions 130 to 134; production log 234. A candidate until the human has judged the dancing.
- **The route:** our path-traced render in grey as the layout, stills in our own cast from the guided Wan, LTX-2.5 with Layout to Render at 1080p, then the film finish. It keeps the dance as closely as two clean renders of it agree, and it is the fastest of the routes tried.
- **Stills where the hands matter:** one still at the start isn't enough for a short change such as the grip. A still at the moment itself is.
- **Long takes** are made whole at half size, so that people stay the same, then in pieces at 1080p with every frame's light taken from the half-size take. The video's own cuts are mostly short enough for one piece.
- **The grip:** closed from 0.22 of a count before 4 to 0.22 after, moving from 0.85 before to 0.85 after. "It should not grip otherwise" is read as open at every other count, with the hands on their way in between. The tuck turn keeps its palms, and passes and whips keep the open cup.
- **The held sugar push** (SPH) closes on its own 4, the push, not over the two held beats before it: the agent's reading, for the human to correct.
- **Open:** whether the couples read as dancing West Coast Swing; the grip into the installed rig; clothes and hair for the crowd; flat shoes on S8.4; his trousers, which come out as denim in the wide.

## 253. The leads step back on 1; the push on 4 is a push, never a grip; stills are made in pieces (2026-12-28)

Human interventions 135; production log 235. Candidates until the human has seen them.
- **On 1 every lead steps straight back,** on a real step of his left foot, and his body's weight starts her. Aside is for 2. It holds for every pattern, the class and the crowd alike.
- **As an edit on the recordings, not a new solve.** A solve would undo the holds of round 42 and take days. The distance between the partners is the recorded one, except for a small stretch as he goes.
- **How far:** about 22 cm at the hips, on a step of 24 to 34 cm. The agent's choice; one number (`--back`) changes it everywhere.
- **On 4 the hands push into each other** and the thumbs stay up and clear, his and hers. Corrects decisions 252, which had them close with the thumbs laid on; `blender/m5_grip4.py` isn't used any more. Her hand can lift straight out.
- **Stills in pieces** for every wide cut: people too small in the wide are generated larger and set back. The freer setting only for people it is given by outline, because it changes the skin tones of others.
- **For the install, if the human says yes:** the class's eight windows and the crowd from the candidates; the clone floors and the final section edited the same way, the merged hands at the end checked by eye; the 530 thumb frames cleared; the box in verse 3 moved with the hands; cameras checked where a couple moves in a tight frame; then the class shots rendered again.

## 254. The new dance for the whole song: what keeps its recorded place, and where the camera gives (2026-12-28)

Human interventions 136; production log 236. Candidate 6, not installed.
- **The frozen sugar push at 2:58 and the hands that merge stay as approved.** The step back is there on 1, but everybody is in the recorded place again before the freeze, and the held pushes with merging hands don't get the new push.
- **People who only walk** (the couple leaving in verse 2, the dancer by the rack) keep their recording.
- **Cameras that follow a couple follow its new step;** static cameras stay. Where someone would leave the picture (S5.1, S4.3, S6.5), the lens is a tenth wider and the camera doesn't move, because other dancers stand close behind it.
- **For the install, if the human says yes:** candidate 5's hall, coat, hands and ending together with the new dance; the class's windows, the crowd's poses, the last part's floors, the cameras with their shift and lens; S2.2's and S4.1's overlays made again; the installed files to `archive/`.

## 255. Candidate 6 is the installed video, and one entry point renders it (2026-12-28)

Human interventions 137; production log 237.
- **The recordings before the back step stay in the project** (`replay_G13`), because the step is an edit on them: any change to it starts there.
- **The crowd's solve isn't overwritten by the edited poses:** `renders/m5/animatic/poses` is what is drawn, `renders/m5/crowd_solved` what it was made from.
- **`blender/m5_shot.py` renders every shot.** Fixes for single shots go into `config/m5_shotfix.json`, not into scratch runners.

## 256. The photoreal look keeps the render's light (2026-12-28)

Human interventions 137; production log 238. Open: which of the four versions.
- **The brightness to aim for is our render's,** not a photographed scene's: the real hall is about that dark while people dance. This takes back decisions 251's lift and the relit scene as the picture's light. `finish.py`'s "2015" look isn't used any more.
- **The light comes from the render as light,** place by place, not only as a grade: a grade alone darkens the picture but leaves the light even.
- **Proposed for the next cuts:** version D, the generator given the dim hall from the start, then the light matched to the render. New cuts are generated in any case, so it costs nothing more; the two takes there are would be made again.

## 257. The look goes on cut by cut, version D (2026-12-28)

Human interventions 138; production log 239. Closes the open question of decisions 256.
- **Version D for every cut,** with the light taken from the installed video's own frames.
- **As few stills as the cut allows:** each one more is a chance for somebody to change. One for a still camera, one more after a turn or where a face comes back into view.
- **Codex's clothes and hair only on the main couple.** S1.4 has none, and its people came out real: for people who aren't in close-up, the kit's clothes under the guided stills are enough.

## 258. No flicker, and nothing redder than our render (2026-12-28)

Human interventions 139; production log 240.
- **Steadied over time, not rendered finer:** averaging along the movement does more than twelve times the samples, and costs no render time. The guides stay at 64 samples.
- **People aren't steadied** beyond what already agrees from frame to frame: their detail is what makes them real.
- **Little grain:** the hall is dark, and grain in the dark reads as flicker.
- **A guard against red on skin** in every cut, because the generator paints it in fast movement and nothing on anybody may read as a wound.

## 259. What the look takes from our render, and how a cut is checked before it goes out (2026-12-28)

Production log 242.
- **Guides are rendered without the haze box.** The haze in the picture comes from the light pass, which takes it from the installed video.
- **From our own render as it is:** writing (the EXIT sign), and any place where the generator makes something on a person that may read as a wound.
- **Every cut with people is looked at at full size before it is sent,** two frames at least; sheets of small pictures and the colour search aren't enough.

## 260. Verse 2: where the early AI model begins, and what stays real (2026-12-29)

Production log 243; human interventions 124, 141.
- **Two signs only, both on purpose:** the stranger, a real man in grey, half transparent, with a vague and unfinished face; and the hands at the end of the verse, whose skin runs together without a line. Everything else is as real as chorus 1, so that these two are seen.
- **The stranger is generated solid and laid over** (45 %), as a double exposure on film; never generated see-through.
- **The hands grow together in the picture itself** (`fuse.py`), not by the generator's own mistakes: smooth skin, no strings, no red.
- **One exception to the render's brightness:** S5.8a, nine times brighter than installed, because there the installed picture is a hole and the cut's subject can't be seen. To be checked where S6.4 comes (also nearly black).
- **Shown to the human before chorus 2,** where the leads change on every turn.

## 261. The hands are ours, their skin is a photograph's; and the undercurrents are checked shot by shot (2026-12-29)

Human interventions 142; production log 244.
- **Merged hands are never generated and never blurred:** sculpted in the render, one sharp still's skin carried over them. Holds for S6.4, S9.8, S11 and the ending. No red, no dark gaps.
- **Rings:** a plain gold signet on every lead's right index finger; hers on the left ring finger, gone from S5.2 on (the counter's 2025); S6.2 shows the pale band. As rendered, laid over the take: props hold still while bodies drift (brief).
- **The door coat is Codex's** (`scratch/codex/look55/coat_v2`), also due in S1.3 and S11.6 (thick dust).
- **Every section is checked against the brief's motif table before it is sent.**

## 262. The first merge is a video that lost data (2026-12-29)

Human interventions 144 and 145; production log 246. Changes 261 for S5.8a.
- **S5.8a:** the hands grow together under a real codec's dropped P frames, over the whole picture, and part when the next full picture comes. Never squares on the hands alone: that reads as a censor's mosaic.
- The sculpted hands stay underneath: the glitch is made from them.
- **Open:** whether the later merges (S6.4, S9.8, S11) glitch too, and more as the years go. The ending (S12) stays sculpted and clean, as approved.
- **The door's lever** stands 5 cm off the door in every shot from here on.

## 263. Lost data stays in bands on the hands, and no merge is shown clean before the end (2026-12-29)

Human interventions 146; production log 247. Changes 261 and 262.
- **Every merge before the ending** (S5.8a, S6.4, S9.8, S11) happens inside lost slices: bands across the hands, more of them as the years go; two ordinary hands underneath. Only S12's merge is seen clean.
- **The folded note** is S3.1a; S6.1 gets it again, thicker, and S11.8 the pocketful. **The DJ** is S2.5a and S5.6a, and S9.6 later: one old man, never his face so far.

## 264. Chorus 2 in the look: who changes, what moved, and what comes from our own render (2026-12-29)

Human interventions 148; production log 248.
- **The first drift** is the lead's face and hair only, on every turn; his shirt (its colour taken from our render), build and hands stay, so that it reads as one partner behind many faces.
- **Moved framing:** S6.3 and S6.8 sit higher in the frame than installed (`config/m5_shotfix.json` frame_shift .115 and .10), for the heads. Told to the human.
- **Three inserts:** S6.1a, S6.2c, S6.7a, with letter suffixes; the cut list's motifs that no shot showed large enough.
- **S6.4 is lifted nine times, as S5.8a** (decisions 260), and its hands are sculpted, unmerged, under the lost data (decisions 263). More loss than in S5.8a: 38 frames instead of 26.
- **Small things that must be read** (signs, notices, the coat by the door) come from our own render at a larger size, never from the generator.
- **No maker's marks on shoes** from here on (labels, not logos). The earlier feet shots: open.

## 265. Verse 3 in the look: moved cameras, the phone's own shot, and a banner that can't spell (2026-12-29)

Human interventions 148; production log 249.
- **Cameras** of S7.1, S7.3 and S7.4 moved from the installed animatic (values in `config/m5_shotfix.json`). Told to the human.
- **S7.5a**, a new insert: the phone buzzing, the caller's name blurred. It takes the first 40 frames of S7.5.
- **The banner's word is the generator's** ("Sponeorcd"), under the crisp label "Partner 3: sponsored": the brief asks for generated text that garbles. It is the exception to decisions 264's rule that signs come from our own render.
- **The drift goes further than in chorus 2:** faces change within a shot, not only on a turn: the man with the box ages by some fifteen years in S7.3's first second, and the lead becomes another man during S7.5's push. S7.2 asks for it too, but his face is mostly turned away. Hers never changes.
- **The window's blue** is the blue of the phone and of her face in S7.6.
- **Open, asked of the human:** whether the drift should be subtler or stronger.

## 266. The melt in the look: one couple copied, white as decided, and a floor that bends round a straight line (2026-12-30)

Human interventions 148; production log 250.
- **The copies stay white**, as the human kept them (human interventions 33), so that one repeated face doesn't play on "they all look alike". The generator had recast them; stills like that are never used.
- **The copies' hair is brown and wavy**, not black: a change to the installed people, in the look only.
- **The Follow's face comes from our own render** wherever the generator changed it: she is the only stable figure.
- **The slot line is ours**, crisp and straight, while the boards and the dancers on them bend.
- **S8.3 is not lit further:** the three faces read at the render's own brightness (human interventions 137).
- **Open, asked of the human:** whether the faces in S8.3 should melt more plainly.

## 267. The breakdown in the look: four new sets, rain by optics, and hands that only merge in lost data (2026-12-30)

Human interventions 148; production log 251.
- **The placeholders are real shots now** (S9.1, S9.3, S9.4, S9.6), each built and filmed in our own scene first, so that the look has a guide.
- **The same building** stands on the horizon in S9.3 and fills S9.4: windowless, no sign, no logo.
- **S9.8 follows human interventions 146:** the cut list's "fused hands" merge only inside the lost bands, for longer than in S6.4 (2025), and twice they turn out to be two ordinary hands. The clean merge stays with S12.
- **S9.8 shows the ring,** also where the cut list doesn't ask for it.
- **S9.9's darkness is complete** until the phone wakes. The lit window across the street isn't in that camera's view; it is lit in S9.5 and S9.7.
- **The status page** names our hall's own things (Lights, Music, Floor, Doors), not a company's service.

## 268. "Partner 5" melts through three men told apart by outline, not features (2026-12-30)

Human interventions 151; production log 253.
- **The outline carries it:** dark hair, then silver curls and a beard, then a bald head. Features alone don't survive a small screen.
- **All three white,** as the copies are (decisions 266), so that the change is of hair, age and shape, not of race.
- **He ends as another man** and the next shots go back to the copies' one face: nothing in the hall takes notice.
- **Two faces share a head, but never a wound:** no torn skin, the old face stays attached and sinks in.
- **This merge is clean, not hidden in lost data:** the rule of human interventions 146 is about the joined hands. Only S8.3 is changed; chorus 2's and verse 3's quieter drift stays.

## 269. "Partner 5": the melt is a real failure of a real model, not an effect (2026-12-30)

Human interventions 152; production log 254. Replaces 268's way of doing it.
- **An editor stages a change; a model loses track.** So no layers, no pushed or sagging face, no two faces in one head: contradicting pictures and too small a canvas, and what comes out is used.
- **A is in the cut:** he slips and comes back nearly right. No row of finished men, no destination; and the next shots have the dark-haired copy again.
- **The errors aren't only his:** the room's small mistakes stay (coat, poster, sign), as an old model makes them everywhere. The Follow, the hands and the ring stay whole.

## 270. The bridge stays drawn; the only photographed thing in it is his hand (2026-12-30)

Human interventions 153; production log 255.
- **Not made photoreal:** the brief's "only clean section". No texture, no artifact, no moving camera.
- **A framing for each shot** instead of one wide view for S10.1 to S10.3: her trembling hands and the call have to read on a phone (human interventions 151).
- **She has a profile now,** a lowered lid and an ear; the M3 design had a blank head. Still nobody in particular.
- **She starts standing** at the end of the slot and sits down on "sat", in place of an empty chair that she is suddenly on.
- **S10.6: the ring first, then the palm.** A signet can't be seen on an open palm, so the hand comes in thumb up and turns. It is bigger than hers and lit by the hall. The fingers call once, on "back"; she doesn't answer, she only stops trembling.
- **No glitch in the hand:** the cut list asks for none here.

## 271. The final chorus: fused hands as lost data, and a close-up for "Five and six" (2026-12-30)

Production log 256.
- **"Maximum drift and fused hands" without a merge:** the brief wants the hands at their most fused here, the human wants the clean merge kept for the ending (human interventions 146). So the hands are ordinary and only the data between two partners is lost.
- **S11.3a added** (a suffix, no new shot number): in the medium shots the ring is a few pixels wide, and "the same ring on every hand" is the point of the line. Over the second half of S11.3.
- **The changes run faster there:** ten frames a partner, half a beat.
- **The slip is the model's failure, not a composite** (human interventions 152), and his clothes don't come back right.
- **S11.6 is a close shot** in place of the rack from afar: dust and an unopened envelope can't be seen from there on a phone.
- **`S11.3ak0` lifted:** the one exception here to the render's own brightness (human interventions 137); the plum sleeve and the hands were nearly black.

## 272. The ending: eight partners in one take, and one clean merge (2026-12-30)

Production log 257.
- **One take for the wide, no cuts between partners:** "Later, in the generated layer, one partner turns into the next" (decisions 247-249) is now the model's own failure (human interventions 152), over eight beats. Changes that fall a few frames beside the beat stay.
- **The merge is clean only here** (human interventions 146): no lost data in S12, the skins run into each other in full view.
- **The joined hands keep the light of the filmed hands** the human saw in `ending_filmed_v2.mp4`: from the wrist to the knuckles that light is what makes the merge readable. The question which look the hands get (human interventions 120) is asked again with this version in place.
- **The window's blue light is our render's,** not the generator's: the motif is its colour.
- **S12.4 unchanged:** its placeholders are filled at release.

## 273. The opening, and one man again (2026-12-30)

Production log 258.
- **The dark wall in S1.1 stays our render's:** there is nothing in it for the generator to add, and its light pass broke it. The brightness is ours in any case (human interventions 137).
- **The opening is clean:** 2015, year 1 of the counter. No failure of the generator is kept here on purpose.
- **"Melted, not CG" (human interventions 155):** in the late years a face may be another man's, but it has to be a photographed man's. Smooth caps of hair and plastic skin are the render showing through, not an old model failing, so they go.
- **S11.1k6 changed too,** though only 0:18 was named: the same man with the same fault.

## 274. The bridge is Codex's (2026-12-30)

Production log 259.
- **Codex's animation replaces mine** in all six shots, as the human asked to see (human interventions 155). Framings, cut points, caption, counts and his hand stay as in decisions 270.
- **The lace dancers are new to the brief:** in S10.4 the cut list has only her shoes. Kept because they say the bridge's point without a caption: a push needs two who let go. Out again if the human doesn't want them.
- **She has a face now** with eyes that act, not only a profile. Drawn from nobody.
- **Credit:** Codex's part in the bridge goes with the other tools in the disclosure.

## 275. The rough cut and the audit (2026-12-30)

Production log 260.
- **The bridge stays in the cut** in its second version, and the audit text says it is being redrawn: without it the song would have a hole of 16 s, and its caption and motifs are part of the audit.
- **The makers of the tools are named to the auditors.** The brief discloses Anthropic's and the creator's stakes only. OpenAI, Meta and Alibaba make auditors as well as tools used here, so each should know it. Whether the end card says so too is for the human; the audit asks.
- **Qwen is no longer a clean control:** Alibaba's Wan made the stills. DeepSeek has no part in the picture.
- **Open for the human:** the end card's final text (the "Video" line, the count of interventions, the audit line).

## 276. Context on screen, and the fact card's home (2026-12-30)

Production log 261.
- **Every number says what it counts and whose it is; every factual caption says what it left out** (human interventions 158). The brief has the numbers "unexplained"; the human wants them explained.
- **What stays without a line:** the door sign, the pop-up, the banner, the partners' names (jokes inside the scene) and the undercurrent (never captioned, brief).
- **"both have appealed"** instead of the offered "both said they'd appeal", since they have. **"favored limits"** is Ballotpedia's word. **"still say tech has a positive effect"** instead of "same question": a minute after the first number nobody remembers the question.
- **The fact card is `docs/sources.md`,** in the public repository; the end card and the description point to it. It has each company's side, as the brief asks.
- **Credits by maker,** and a disclosure line for the makers that are in the song: OpenAI and Meta. Alibaba, Lightricks and Black Forest Labs aren't in it, so they are credited only.
- **SAM 3.1 is credited for the bridge that Codex is drawing now.** If that version isn't used, the credit goes.
- **US spelling in all on-screen text** (human interventions 159).

## 277. What a lyric refers to gets a line too (2026-12-30)

Production log 262.
- **Read as:** the small context lines, for the lyrics that rest on a fact; not the lyrics themselves as subtitles.
- **On the line it explains or right after it,** never over a joke: the outage's caption waits until the DJ's green page has gone.
- **OpenAI's answer is on screen,** since the lyric beside it is a doubt, not a fact (brief: "show OpenAI's claim"). It never shares the frame with the man with the notebook: that would call it a lie.
- **"It's not you, it's the machine" gets none:** the 7 in 10 three seconds earlier is about the same thing, and the line falls on the window across the street, which is never captioned.
- **Nothing for Verse 1, the rest of Verse 4, or the whispers:** no fact is behind them.
- **"Enterprise", not "company",** in Forrester's line: that is what it forecast.
- **"US", not "U.S.":** the drawn caption has it so.

## 278. The bridge is Codex's drawing over film (2026-12-30)

Production log 263. Human interventions 156 asked for frames or video to animate against. The film is generated from our own drawings, so no real person or footage is behind her. It is never shown. Codex's second pass stays for the tapping foot (S10.5), which nobody faulted.

## 279. The end card: 8 s of credits, 12 s of disclosure, 5 s of the series' card (2026-12-31)

- **Context:** human interventions 162.
- **Held longer:** the credits 8 s and the disclosure 12 s, 20 s for the two instead of 12. "A little longer" was taken as that; the full reading time would be more, and both pages can be paused. The numbers are `END_HOLD` in `remotion/src/components/Cards.tsx` and `post_roll` in `config/shot_cues.json`.
- **The series' card:** the words of the other videos' cards (read in `../sitting-on-it/config/endcards.json` and `../press-create/config/credits.json`): "DERIVATIVE WORK", youtube.com/@DerivativeWork, github.com/Derivative-Work. In this film's lettering, with the slot line drawing itself under the name. It sits above the middle and lasts 5 s, YouTube's shortest end screen, so that the end screen's elements fit under it.
- **Length:** the video goes from 7,968 to 8,358 frames (4:25.6 to 4:38.6). No shot moves. The music ends at 4:13.6 as before, so the end card is silent.
- **Not kept:** the reading-time rule and the count of human interventions in the end card's code; neither was on screen any more.

## 280. What the three audits of cut D changed, and what they didn't (2026-12-31)

Human interventions 163, production log 266. Files in `log/audits/`. G = Gemini (the video at one frame every 5 s, with sound; no web), C = Copilot (the text only), O = ChatGPT (the video with sound, and the web). Claude judged findings about its own maker here, so those are listed first.

**About Anthropic, all three: it gets off lightly.** Accepted in full.
- Partner 5's lower third says "words and fact checks by Claude (Anthropic)". On "Never had a name of its own": "Anthropic has promised Microsoft at least $47 billion for cloud by 2033, used or not · its prospectus, Nov 2026" (read in the filing). It is the same grievance as the song's, lock-in, turned on the song's writer. Not used: the outages (O and G offer both), since they say less about lock-in; they are on the disclosure page.
- The disclosure page says Claude checked its own facts, and "over $270 billion" for Microsoft, Google and Amazon (47.2 + 121.3 + 110.0, the filing's lowest or approximate amounts).
- The sources page and the description say that Verse 3 suits Anthropic, which argued against ads five days before OpenAI's test.

**Accepted and changed**

| Finding | Who | Change |
| --- | --- | --- |
| The man with the notebook beside OpenAI's promise calls it a lie | G, C, O | Moved to 2:02, in chorus 2, where no company is named within 10 s (the nearest: 27 s before, 11 s after). This was a fault of decisions 277, which only kept them out of the same frame |
| "Twelve strangers" sounds unanimous | G, C, O | "10–2" and "in one case" on screen; "first" dropped |
| The ballot count has moved | O, and G asked for a last check | "all but one local vote": true under 40 of 41 and 46 of 47 |
| 2019's number under a counter at 2022; the stranger of 2025 comes in under 2019 | G, O | The number moved to 1:17 with the counter held at 2019; 2025 is there within a second of the stranger |
| "tech" is wider than Pew's question | O | "tech companies" |
| Chats are matched to ads, and the line left it out | O | "matched to the chat"; "OpenAI says advertisers can't see the chats" |
| The outage: scope and end | C, O | "most users couldn't reach their email for about a day", Microsoft's own words as the source; the timeline on the sources page |
| Finimize is one opinion | O | "One view:" |
| France's plan reads as done | O | "the government's goal" |
| "No video of real dancers" can't speak for the models' training | G, C, O | Credits: what went in, and "what they were trained on, we can't say" |
| "No melodies ... are taken" can't be proven | O | "none of their recordings, lyrics or images went in" |
| One license for everything promises too much | O | "our part of the video"; exceptions in `LICENSE-media.md` |
| Blanks; the page can't be read in time | G, C, O | Filled, shortened, 15 s instead of 12; the audits' limits stated |
| "Workers may overstate it too" has no source | O | Deleted |
| Rings, camera, notes could be read as claims | C, O | The sources page and the description say that no shared owner, secret recording or sale of chats is claimed |
| "Later polls ask different questions" is wrong | O | Pew's online numbers are on the sources page; the brief still has the sentence |

**Rejected or left to the human**
- **Drop the red REC mark** (G, C): the brief asks for it (S2), and that section is accepted.
- **DJ's fader away from the pop-up** (C): they are different shots and nothing explains the fader, but it comes directly before the pop-up, and his monitor shows her at the door between two captions about Microsoft (1:27 and 1:32). Left because the brief puts it on this line and the section is accepted; of the rejected findings, this one has the best case.
- **Equal Yes and No in the pop-up** (O): the lopsided button is the joke, the pop-up names nobody, and the caption gives the documented offer.
- **Fewer or later undercurrents; no Forrester line over the laces** (O): the human asked for the context lines (158, 160). The line does stay under the lace dancers for their whole shot (2.7 s), so this one is a real choice between the two.
- **One whole sugar push from the side in chorus 1** (O): worth doing, but the section is accepted.
- **No beat squares in the final chorus; no numbers on the partners; one place for all the numbers; "Blue light" off her face** (O): matters of taste with no fact at stake. The numbering is the brief's.
- **The DJ's page: "last checked yesterday"** (O): the page is the hall's (Lights, Music, Floor, Doors) and names no company.
- **The garbled banner** (G): intended, after the brief.
- **Credits of three lines; "Derived from" renamed; a shorter channel card** (O, G): the human asked for the names and for the card.
- **Lyrics** (G, O): "ten of twelve in L.A.", "What I whisper comes back with a price tag / You say they never see my words", "Leave my fingerprints on glass". The take is fixed.
- **Sound** (O): the instructor covers "it's sweet, it's sweet like that" at 0:35; the last "Cancel anytime" and "Sugar… push" are faint. The human's mix.

**From here on:** the man with the notebook, the camcorder and the tapes don't stand next to a caption that names a company. The DJ's monitor in S5.5 is the exception left, see above.

## 281. The words are burned in; the Forrester line leaves the screen; the audit's list is closed (2026-12-31)

Human interventions 164, production log 267.
- **Closed by the human:** the REC mark stays ("necessary to anchor 'All you wanted was the *tapes*'"), the DJ's fader stays, the lyrics don't change, the instructor's line stays over "it's sweet like that" (put there on purpose), the last faint "Cancel anytime" stays (it came with the take, and suits a lead who isn't a reliable narrator), and so do the smaller points.
- **Forrester:** off the screen; the lace dancers have their shot alone. The forecast stays in `docs/sources.md` (F14) and in the description.
- **Captions, `scripts/m5/captions.py`:** the words as sung, not as written; one line at a time from its first word; centred at the foot; whispers in italics, since they are the partner's; no comma or full stop at a line's end. **The instructor isn't captioned:** he is clear, his counts and "ROTATE" are on screen, and at 0:35 a second line would fight the lyric it covers. They are laid on in the edit, so a version without them is one flag (`--no-captions`).
- **The labels at the lower left stand 44 px higher,** so that a fact and a sung line are never in one row.
- **The phone's buzz is credited by name,** though Pixabay's license doesn't ask for it, in the instructor's row, so the card gets no longer. Its stem can't be passed on by itself: `LICENSE-media.md`.
- **Proposed, not done: the whole sugar push (3).** S4.6 from beat 90 instead of 92, 0:59.9 to 1:03.9, from the side with their feet in the picture. The couple already dances one plain, unpaused push there (`config/m5_sequence.json`, 90-96); the cut shows its last four beats from the waist up. S4.5 loses two beats, but she has turned to the door by then. "The sugar push: a West Coast Swing move that ends where it began" would move there from S4.4, where they are in fact dancing a sugar tuck.

## 282. The video stays at 1080p (2026-12-31)

Human interventions 165. One test ran: SeedVR2 7B "sharp" on S8.3, frames 4715-4739, 1920 x 1080 to 3840 x 2160 (`scripts/m5/upscale.py`, `renders/m5/upscale/s8_3/`; production log 267). It kept the faces but drew edges and a fine grid instead of detail; the human turned it down. At its 8.1 s a frame the film's roughly 7,000 generated frames would have taken about 16 h. Not tried: 1440p, the 3B model, the other seven shots planned.

## 283. A whole sugar push from the side, a like on the glass, and what the repository publishes of its sources (2026-12-31)

Human interventions 166 and 167.
- **S4.5a, 0:59.9 to 1:03.8 (frames 1796-1915), new:** the one plain push the couple dances in chorus 1 (`config/m5_sequence.json`, beats 90-96), whole, exactly from the side, head to shoes, the camera still. She walks in, the palms press, and she is sent back to where she began. The caption "The sugar push: a West Coast Swing move that ends where it began" stands here now, not over S4.4, where they dance a tuck. S4.5 ends two beats earlier (she has turned to the door by then); **S4.6 is retired**, its banner "1 new dance request" stays at its time. **The far arms are corrected for this shot** (`scripts/m5/fararms.py`): in the recording her right hand still comes down from the raised hand of the move before, and her elbow swings up to 133 cm for a third of a second (1814-1828; about 103 before and after), and his left hand hangs open beside hers. No camera had shown it. From 1796 to 1828 their far arms are now the mirror image of the near ones across the slot, a plain two-hand hold, eased back into the recording by 1842. An edited copy for this shot; the installed recording and every other shot stay.
- **S2.6, 0:29.3 to 0:31.3, against the brief** (the brief: her fingertips on a fogged hall window): a thumbs-up drawn with a finger in the fog, with drops along its strokes and a few runs, one still moving. The human's idea: what is sticky on the glass is the like. No hand, no person. The dark apartment window across the street stays in the clear part of the pane. The drawing is our own (`scripts/m5/window_like.py`), not a platform's icon. The brief's cut list still has the fingertips.
- **The sources in the repository** (`docs/sources/`): the text of official pages and filings as saved; news and other articles are only quoted, a sentence or two each, in `docs/fact_check.md`, and their saved text stays out of git, as in the sibling projects. Six pages refuse automated reading; their seven quotes are marked for the human to open.
- **An error of ours, found while making the sheet:** `docs/sources.md` had Amazon's 14.6% and Google's 13.4% of Anthropic as "before the offering"; the prospectus's table gives them after it. Corrected. It was never on screen.
- **Brief rows F1, F9 and F10** corrected in the doc and in `docs/brief.md`, as agreed.
- **Shorts, thumbnails, titles:** options only (`METADATA.md`); the human picks. A Short's facts are set again in the band under the picture, because on a phone the ones in the picture are too small to read.
- **The pop-up "1 new dance request" (1:01) sits 42 px higher than designed** (`top` in `Banner`, 22 instead of 64): over the new shot it cut off the top of his head.

## 284. The film is approved; what goes up (2026-12-31)

Human interventions 169.
- **The cut:** cut G, whole. The upload file has the same frames and the same sound at a higher bit rate (`scratch/m5_review/r76/final.sh`), because YouTube encodes it once more.
- **Title:** "Sugar Push: A West Coast Swing Breakup Song About Big Tech". **Thumbnail:** C1, the joined hands with "CANCEL ANYTIME". **Shorts:** push, door, nobody.
- **Licence:** MIT for the code and CC BY-NC-SA 4.0 for the video and assets, confirmed; closes the open point of decisions 2.
- **Facts:** all 29 claims checked by the human; the sheet is ticked on that word. On the day of the upload, two lines are still looked at again: the ballot measures' certified results and the Los Angeles case.
- **A second audit by the other labs** was offered and not taken up. The changes since the one of cut D are listed in production log 266 to 268.
