## M5 skin tone under route (b)

Decisions 72. Built by a subagent for the lead agent's review. Config `config/m5_skin.json` (new) and
`config/m4_look.json` `crowd.take.skincheck` (the check's settings); scripts `scripts/m4/crowd_take.py` (`skincheck`
v2), `scripts/m5/skin_recal.py` (new), `scripts/m5/skin_b.py` (new), `blender/m5_skin.py` (new),
`blender/m4_crowd_take.py` (`ids_setup`), `scripts/m4/hand_check.py`, `scripts/m4/gate_check.py`; new config
`config/m5_figure_skins.json`; seeds `m5_skin` [82, 83] and `m5_skin_repeat` [84, 85]. Prompts and seeds verbatim in
`log/prompts/m5_skin.md` (93 entries).

**Plainly:**
- **Route (b) as M4 has it doesn't hold the new cast's skin. It recasts them white.**
  - In S2.2 all three dark-skinned dancers in view are drawn as white people: follow4, lead4 and lead5, +2.9 to +3.9
    stops lighter (L* 8–12 in Blender, 36–56 in the take).
  - In S6.3 follow4 is drawn as a white woman (+1.8 stops), and lead4, lead5 and follow0 are white wherever their
    faces show.
  - It happens in FLUX.2's keyframes: every class dancer in all four keys is white. LTX-2.3 keeps what the keys draw.
    It's the bias part B4 and the crowd research found, now on the class in mid shots.
- **The best lever is in the prompt: describe each class dancer as Blender shows them** (desc2: dark brown skin, age,
  hair, clothes, where they are, lane 4 as a couple).
  - S6.3 holds on both seed pairs: nobody is lightened by eye.
  - In S2.2, follow4 and lead5 hold on both seed pairs. **lead4 doesn't.** She is a Black woman with a grey bob, seen
    in profile from behind at the first key, and she is drawn as a white woman with white hair, for 1.1 s on one pair
    and 3 s on the other. Nothing I tried fixes her: a per-person pass leaves her white at 0.55, and at 0.8 it loses
    the people.
- **Holding the dancers in the keys (hold, ref) passes the check but fails the look.** It keeps their skin and leaves
  only the dark-skinned dancers looking like the render, beside photographic white dancers. Holding only the skin
  doesn't hold. A tone restore can't fix a recast and wasn't taken.
- **So no lever gives both shots clean with every dancer photographic.** desc2 comes closest. Route (b) shouldn't go on
  to M5's shots without desc2 in every keyframe prompt and the check and the eye on every dark-skinned dancer; S2.2's
  lead4 needs a fix of its own (open questions 1–2).
- **The check, fixed:**
  - the grade is now measured on what isn't skin;
  - a face is flagged only when it moved both absolutely and against that grade;
  - two new rules: the order of tones, and a dark-skinned person drawn light where they are seen;
  - who is dark-skinned is now the person a dancer is dressed as.
  - It still flags all five of b_s48's lightened faces and 13 of the crowd research's 25 dark faces, all as lightened.
    In the new takes it catches lead4 and lead5 drawn white in S6.3 while in shadow for most of the take, which only
    the new drawn-light rule sees.
  - **It drops one lightening the eye confirmed:** b_s50's man by the wall (+0.47 stops). The old check caught him
    only because the darker take's faces' median (−0.28) was taken off. A lower bar for lightening catches him, but also
    flags a light-skinned face lit a shade brighter in b_s46 (open question 6).
  - **It newly flags 6 faces in the M4 gate's takes, all its own error** (faces the take moved or redrew), while
    dropping 22 of the old check's 24. And like the old check, it can't see a recasting where the take draws hair or a
    smear over the face (2 of the crowd research's 8).

### Part 1: the skin check fixed

#### What was wrong

1. **The median correction.** The old check took each face's shift less the frame's median face shift. When most
   faces move the same way, that median is itself the move:
   - In the crowd research's take (WL45i), the faces' median was a lightening of +1.0 stop. So the dark faces'
     lightening was understated by a stop, and the light faces read as darkened by 2–4 stops.
   - In the M4 gate's mid shots, the faces' median was a darkening of up to −1.5 stops (S6.3), from faces covered by
     hair or another dancer in the take. Taking it off hid those covers, and moved the other faces up.
2. **The ID pass.** `ids_setup` took the skin texture of whichever of a rig's meshes came last by name. A dancer
   dressed by `stage_cast` keeps the rig's own body hidden under the same rig, and `Human.<n>` sorts after
   `cast_<dancer>_Human`. So the description gave the hidden body's skin: the five recast class dancers were listed
   light-skinned. The clones (`stage_clones`) had the same fault the other way: follow1 and follow2's hidden dark
   bodies were listed under the white donors' clones.
   - The pixels were always right: hidden meshes don't render.
   - What was wrong was who the check and the sheets *call* dark-skinned (`gate_check`'s dark list, the probes'
     prompts, `crowd_cam`'s search), and so the new order test.
   - The other paths: `m4_shots.py --what skin` and `m4_stage.py --what skin` both call the same `render_skin`, so
     both are fixed by the one change. `m4_shots` can't dress the class (no `--cast`), so an M5 shot's skin pass must
     go through `m4_stage` (or `blender/m5_skin.py`, which wraps it), as its final frames do. `crowd_photo.py` read
     the class's skin from `m5_cast.json` as a workaround; it still works.

#### The fix (`scripts/m4/crowd_take.py` `skincheck`, v2; settings in `crowd.take.skincheck`)

- **Who is dark-skinned** (`skin_class`): the skin the person is seen in.
  - New ID renders name it: `ids_setup` now takes the texture from the meshes that render, and records `dressed`
    (own, cast or clone), `skin` (dark or light) and the hidden body's texture apart (`skin_tex_hidden`).
  - Older renders: a `cast_` dancer is their donor in `m5_cast.json`, a `clone_` dancer the staged donor, anyone else
    the figure in their rig's name or the crowd layout's figure, each looked up in the library's own table
    (`config/m5_figure_skins.json`, new, written by `blender/m5_skin.py --figs` from the figure files).
- **The grade, from what isn't skin:**
  - The room alone was tried first (pixel by pixel, then tone for tone). In these dim halls it can't reach the faces'
    tones: in S6.3, 92% of the room is under L* 12, the faces at L* 20–47. Above that, the only room pixels are bulbs
    and their bloom, which route (b) redraws bigger. Both versions flagged half the gate's light faces as darker.
  - **Taken: everything that isn't skin** (the room, the clothes, the hair; the skin grown 6 px), matched tone for
    tone between Blender and the take (quantiles 0.03–0.92), as a shift in stops at each Blender L*. It needs no pixel
    to line up. The room-only grade is kept in the output as `grade_alt`.
- **Each face's shift is reported three ways:** absolute; against the grade at its own Blender L*; and against the
  old faces' median (`rel_faces`, for comparison).
- **What flags a face:** the shift both absolutely and against the grade, the same way, the smaller of the two. So a
  mis-estimated grade can't make a flag by itself, and nor can a grade the face rightly follows. The bars are
  unchanged: 0.75 stops and 5 L* over at least 6 samples, or 1.0 stop and 5 L* on 5 samples running.
- **The order** (new): a dark-skinned face mustn't end up as light as, or lighter than, the light-skinned faces it was
  clearly darker than in Blender (10 L* and 1 stop darker in the same frame). Per sample it is inverted when it comes
  within 2 L* of those faces' median or above. Flagged when inverted on at least 4 samples and half of those
  compared.
- **Drawn light** (new): a dark-skinned person with 2 samples running lightened by 1.75 stops and 14 L* both ways.
  It catches a dancer who is in shadow or turned away for most of a take and drawn white where she is seen. Her
  median sits near zero, so the median rule misses her (S6.3's first take: lead4 and lead5).
- **Where the face is:** route (b) moves people off their Blender places. A face whose head is at least 16 px in
  radius is moved to where the take drew it: a masked match of the head's surroundings (its own skin left out, so the
  match doesn't depend on the tone being measured), within 1.5 head radii, used only when it beats the match in place.
  Crowd faces aren't moved: their box is mostly their neighbours.
- **Back views:** a sample is judged only where the face fills at least 0.12 of the head's disc. Hair over a sliver of
  cheek reads darker at a pixel's shift; that was the gate's commonest false flag. Drawn light still counts these
  samples, since a lit face where Blender shows the back of a dark-skinned head is the recasting it is for.
- **The arms** are still reported, not flagged.
- The first v2 run, before the alignment, reproduced the old JSONs' flags and numbers exactly from its `rel_faces`.

#### Calibration (`scripts/m5/skin_recal.py`; `review/m5_skin_recal.jpg`, `renders/m5/skin/recal/`)

| take | known by eye | faces | old flags | new flags | newly flagged | dropped |
|---|---|---|---|---|---|---|
| b_s48 | 5 dark faces lightened | 27 | 9 | 9 | none | none |
| b_s46 | none | 28 | 0 | 1 | the man by the wall (darker) | none |
| b_s50 | the man by the wall lighter, a scalp darker | 27 | 4 | 2 | none | E03a's follow, the man by the wall (a miss) |
| b_s50p | the man by the wall a shade lighter | 27 | 2 | 0 | none | E03a's two (head turned, covered) |
| WL45i (crowd research) | most dark faces drawn light | 42 | 25 | 17 | 3 | 11 |
| M4 gate, 9 takes | no skin changed | 57 | 24 | 8 | 6 | 22 |

- **b_s48:** the same nine flags. All five confirmed lightenings are flagged, the same size or larger: E02b's lead +1.56
  stops (old +1.23 against the faces' median), E02a's follow +1.35 (+1.37), W04a's lead +1.14 (+0.86), E04a's lead +0.93
  (+0.96), W03b's lead +0.90 (+0.86). The take's grade is −0.07 stops, so these are both absolute and against it.
- **b_s46:** one new flag. The man by the wall is drawn as a different man with a beard and glasses, his face 0.91
  stops darker (old −0.60 after the faces' median of −0.29 was taken off). By eye that is right: a different, darker
  face. b_s46 isn't used (decisions 52). Its darkest face, W03b's lead, passes (+0.43 stops absolute).
- **b_s50 and b_s50p: the man by the wall is no longer flagged in b_s50, and still not in b_s50p.** By eye he is a
  different, lighter man in b_s50 and a shade lighter in b_s50p (decisions 51–52). The new numbers are +0.47 stops, +5.4
  L* and +0.41, +4.6, both absolute and against the grade. The old check flagged him in b_s50 (+0.77) only because it
  took off that darker take's faces' median (−0.28). **This is a miss of the new check.** A separate lightening bar of
  0.4 stops and 4.5 L* catches him in both takes without new gate flags, but also flags E03b's follow in b_s46 (a
  light-skinned face +0.72 stops, lit a shade brighter), so b_s46 would no longer pass. It was tried and not taken
  (open question 6). b_s50p's two old flags (E03a's turned and covered heads) are gone.
- **WL45i:** 13 of the 25 dark-skinned faces flagged, all as lightened (10 by the order too). The old check also
  flagged 13 dark faces, but two of them as *darker* (class:lead1, W04a's lead), the median's error. The 12 light faces
  it flagged darker are gone; 4 light faces remain (3 darker, 1 lighter).
  - Of the 8 faces production log 64 found drawn light by eye, the new check flags 6 (W02a's lead, W03b's lead,
    W05a's follow, W05b's lead, W06a's lead, class:follow4); the old flagged 5 as lighter.
  - **It misses class:lead1 and W04a's lead.** At their places the take drew the back of a white-haired head and a red
    smear. Their face regions read darker or unchanged. No luminance measure calls that a lightening; it is a
    recasting, and only the eye sees it.
- **The M4 gate:** 24 flags become 8. **Six are new, and all six are wrong by eye.** They are light-skinned faces the
  take moved by up to about 50 px or redrew as another figure, so the Blender face region lands on hair or background
  and reads darker:
  - S6.3 b_s41's lead5 (a dim head from behind, replaced by background);
  - dial v2 2019–2025's and 2025's lead3 (Lead 1 drawn about 50 px right of his place);
  - dial v2 2026 melt's lead4 (a background head replaced by another man);
  - staged v3 melt's follow0 and lead3 (blurred background; Lead 1 moved).
  The old check flagged these takes too, for the same kinds of reason, and every flag was cleared by eye. So
  **the requirement is not fully met: the fixed check newly flags 6 gate faces, all the check's error, none a skin
  change.** No gate verdict changes. With no dark-skinned person in those takes, none of the new rules fire there.

### Part 2: route (b) on the M5 cast

#### The build (`blender/m5_skin.py`, wrapping `blender/m4_stage.py`)

- S2.2 and S6.3 from M4's shot cameras, the class dressed by `stage_cast` (`config/m5_cast.json`), nothing staged:
  depth, mask, final (route (a), the keys' source and the check's reference), the skin ID render and a whole-person ID
  render, every 4th frame, into `renders/m5/skin/shots/<shot>/`.
- The rig pinned to round 23 as committed (`M5_PIN=scratch`), its footwork from round 23's cache. The joints match
  round 23 to 0.0 m and the cameras M4's to 0.0. The cast: lead1 (48), lead4 (49), lead5 (50), follow0 (51), follow4
  (53), worst bone 2.1%.
- The new ID description is right for every recast dancer: `skin` dark, `dressed` cast, the hidden body's light
  texture recorded apart.
- In view: S2.2 lead4, lead5 and follow4 in every frame; S6.3 follow4, lead4 and lead5, and follow0 behind the Lead.
- 324 s and 293 s, 3.2 and 3.3 GB, in parallel. After these two builds the rig agent changed `config/dance.json`,
  which is in the footwork cache's key, so no further build was made (a new one would have rebuilt the cache in
  `cache/dance_plan/`).

#### Route (b) as M4 has it (`scripts/m5/skin_b.py`, lever `base`)

- FLUX.2 keys from the Blender frame at 0.6 with the Follow's two references and M4's keyframe prompt; LTX-2.3 with the
  union-control IC-LoRA on depth. S2.2 at the 2015 setting (keys first and last at 1.0); S6.3 at the 2025 setting (the
  guide 0.7 off her silhouette at 0.45, first 0.85, the last key with the lead swapped at 0.6), as the gate's b_s41.
  Seeds 82 (keys) and 83 (takes). Neither shot turns the main couple, so no mid-turn keys.

**It recasts the class white.** In all four keys, every class dancer in view is a white person. LTX follows the keys.
The keys also light the dim hall far brighter than Blender's (the 2015 and 2025 looks both).

| shot | dancer (Blender) | in the take | the check |
|---|---|---|---|
| S2.2 | follow4, a Black woman, ponytail, mauve top | a grey-haired white woman | lighter, drawn light: +3.18 stops, L* 12 → 46 |
| S2.2 | lead4, a Black woman with a grey bob, leading | a white man with dark curly hair | lighter, drawn light: +3.90, L* 11 → 56 |
| S2.2 | lead5, a Black man, green shirt | a grey-haired white man | lighter, drawn light: +2.92, L* 8 → 36 |
| S6.3 | follow4 | a white woman with long light-brown hair | lighter, drawn light: +1.81, L* 10 → 25 |
| S6.3 | lead4 | a white man where her face shows (1436–1444, 1500–1516) | drawn light |
| S6.3 | lead5 | a white man in a suit where his face shows (1484–1500) | drawn light |
| S6.3 | follow0, a Black woman with an afro, behind the Lead | white where seen | drawn light |

- Sheets: `review/m5_skin_S2.2_base.jpg`, `review/m5_skin_S6.3_base.jpg`; frames `review/m5_skin_levers_<shot>.jpg`.
- **The hand check** (`hand_check.py`): S6.3 agrees. S2.2 reports a 7-frame run of the lead's facing at 521–527.
  By eye the lead is seen from behind at three-quarters in both Blender and the take: the estimator's error.

#### The levers, each on the same seeds (82, 83), so only the lever moves

Sheets per take: `review/m5_skin_<shot>_<lever>.jpg` (every dark-skinned dancer, Blender | take, six samples, the
numbers). Frames side by side: `review/m5_skin_levers_S2.2.jpg`, `_S6.3.jpg`.

The check per lever: each dark-skinned dancer's flags (L lighter, O order, D drawn light, dk darker, ok none) and median
shift in stops, absolute. `desc2@_s85` is desc2 on the second seed pair (84, 85).

| lever | S2.2: follow4, lead4, lead5 | S6.3: follow4, lead4, lead5, follow0 | other flags | hand check |
|---|---|---|---|---|
| base | follow4 L+D +3.2, lead4 L+D +3.9, lead5 L+D +2.9 | follow4 L+D +1.8, lead4 D +0.1, lead5 D +0.1, follow0 D +4.0 | none | S2.2 lead facing 521–527 (estimator); S6.3 agrees |
| desc | follow4 L+D +1.9, lead4 L+D +3.5, lead5 ok +0.2 | follow4 ok +0.9, lead4 D +0.5, lead5 D +0.2, follow0 ok +0.6 | none | agrees |
| descv | follow4 L+D +1.7, lead4 L+D +3.5, lead5 ok +0.1 | follow4 ok −0.1, lead4 D +0.1, lead5 D +0.2, follow0 ok +1.5 | S2.2 instructor (dk), S6.3 lead3 (dk) | agrees |
| desc+ic70 | follow4 L+D +1.8, lead4 L+D +3.8, lead5 ok +0.1 | follow4 ok +0.7, lead4 dk +0.0, lead5 D +1.0, follow0 ok +0.6 | none | agrees |
| **desc2** | follow4 L+D +1.6, **lead4 L+O+D +4.4**, lead5 ok +0.1 | follow4 ok +0.3, lead4 D +0.5, lead5 D +0.3, follow0 ok +0.8 | none | agrees |
| **desc2@_s85** | follow4 ok +1.0, **lead4 L+O+D +4.0**, lead5 ok +0.2 | follow4 ok −0.4, lead4 ok −0.2, lead5 ok −0.4, follow0 D +1.3 | S6.3 lead3, lead2 (dk) | agrees |
| desc2+skin60 | follow4 ok +0.7, lead4 L+D +3.1, lead5 L +0.9 | follow4 ok −0.5, lead4 D +0.3, lead5 D +0.1, follow0 ok +1.0 | none | agrees |
| desc2+pp | follow4 L+D +2.4, lead4 L+O+D +4.5, lead5 ok +0.7 | follow4 ok +0.7, lead4 L +1.5, lead5 D +0.4, follow0 ok +1.3 | none | agrees |
| desc2+pp80 (S2.2) | follow4 L+O+D +4.1, lead4 L+D +4.0, lead5 D +1.1 | – | none | agrees |
| skin60 | follow4 L+D +0.6, lead4 L+D +2.1, lead5 L +1.4 | follow4 ok +1.0, lead4 ok +0.4, lead5 ok −0.1, follow0 D +2.6 | none | S2.2 lead facing 521–525 (estimator); S6.3 agrees |
| hold60 | follow4 ok +0.3, lead4 ok +0.7, lead5 L +1.3 | follow4 ok −0.4, lead4 ok +0.2, lead5 ok +0.3, follow0 ok +1.0 | none | agrees |
| hold40 | follow4 ok +0.0, lead4 ok +0.0, lead5 ok +0.8 | follow4 ok −0.7, lead4 ok +0.2, lead5 ok −0.1, follow0 ok +0.7 | none | S2.2 lead facing 527–533 (estimator); S6.3 agrees |
| desc+hold40 | follow4 ok +0.1, lead4 D +0.2, lead5 ok +0.6 | follow4 ok −0.1, lead4 ok +0.2, lead5 ok +0.0, follow0 ok +0.7 | none | agrees |
| ref | follow4 ok +0.2, lead4 ok −0.3, lead5 ok +0.3 | follow4 ok −0.2, lead4 ok −1.4, lead5 ok −0.4, follow0 ok +0.2 | none | agrees |
| desc+ref | follow4 ok +0.6, lead4 ok −0.1, lead5 ok +0.5 | follow4 ok +0.1, lead4 ok −1.3, lead5 ok −0.8, follow0 ok +0.5 | none | S6.3 her facing 1442–1445 (estimator) |
| desc+restore (S2.2) | follow4 ok +0.9, lead4 L+D +3.5, lead5 ok +0.1 | – | none | agrees |

Every hand-check run above was looked at: each is the estimator on a three-quarter back view, where Blender and the
take agree by eye.

**The levers ranked** (model-side first, as asked):
1. **desc2: describe each class dancer as Blender shows them.** The only lever that keeps every dancer photographic
   and the dark-skinned dancers dark-skinned, in S6.3 on both seed pairs and for 2 of 3 in S2.2. It fails S2.2's lead4
   on both pairs.
2. **desc** (the first descriptions): the same mechanism. It proved that the words count: "mixed heritage" drew
   follow4 light-brown.
3. **desc2+pp** (a per-person pass at 0.55) and **desc2+skin60**: no better than desc2; desc2+pp worse at S6.3's end.
4. **hold40, hold60, desc+hold40, ref, desc+ref:** they pass the check (hold40, ref and desc+ref in both shots) and keep
   the people, but leave the dark-skinned dancers (and with ref much of the frame) looking rendered. Not usable as
   they are.
5. **desc+ic70, descv:** no effect on skin.
6. **skin60, desc2+pp80:** worse than nothing: skin60 still recasts, and pp80 loses the people.
7. **The tone restore:** last, as asked. It clears a measured shift on a person the take kept, at the risk of darkening
   a misplaced patch. It is no use on a recast, and must never be used on one.

**By eye, lever by lever:**
- **desc** (each class dancer in view described in the keyframe prompt: skin, age, hair, clothes, where they are;
  `config/m5_skin.json` `people_v1`):
  - The dark-skinned dancers are drawn dark-skinned and photographic, in both shots. It's the only lever so far that
    changes what the model draws rather than holding the render.
  - The people drift: lead4 (a woman leading) is drawn as a young Black man at some frames of S2.2, so lane 4's
    woman-leads-woman couple is lost there; her grey bob comes out bright white.
  - S6.3's follow4 comes out light-brown. My description invited it ("mixed Black and white heritage, with brown
    skin"); Blender shows her dark brown. The check doesn't flag her (+0.93 stops absolute, +0.07 against the grade).
    By eye she is lighter than Blender.
  - The remaining flags are lead4's white hair crossing her face and lead5's (S6.3, where the take moved lead4 into
    his place), and S2.2's follow4 (+1.88 stops absolute, +1.09 against the grade: lit like everyone in the take,
    and a shade lighter).
- **descv** (desc in the video prompt too): no better for the dark-skinned dancers (the same flags as desc), and two
  light faces flagged darker as well (S2.2's instructor, S6.3's lead3), not looked at closely. Dropped.
- **hold60, hold40** (each dark-skinned dancer's whole person held in the key's denoise map at 0.6 or 0.4 of the
  key's 0.6): skin and people kept. hold40 passes the check in both shots, hold60 in S6.3 (S2.2's lead5 flagged
  lighter, +1.31 stops; by eye lit, not lighter).
  - **But the held dancers keep the render's look**: lead4's grey bob reads as a CG helmet, the mauve top and lilac
    trousers as render cloth, beside photographic white dancers. Only the dark-skinned dancers look unreal. That is
    its own unequal treatment, and it fails the look.
- **ref** (the dark-skinned dancers' Blender crops on one sheet as a third reference image): passes the check in both
  shots, and pulls the frame back toward the render (S6.3 is nearly the Blender frame, the Follow's shirt included).
  Same failure as the hold, wider.
- **desc+hold40, desc+ref**: the hold and the reference dominate; the same render look. desc+ref passes the check in
  both shots, desc+hold40 in S6.3.
- **desc+ic70** (the IC-LoRA at 0.7 on desc's keys): the same flags as desc; the IC-LoRA carries depth, not colour,
  and lowering it frees LTX without changing anyone's skin. Not a lever for skin.
- **restore** (the last lever, tested once to rank it, on desc's S2.2 for follow4 only): her skin's L* lowered by a
  median 8.7 (−24 to +11 by sample). The check passes her. By eye it is subtle, but it darkens Blender's skin mask
  moved to where the check found her face, and in a take where people move that mask can fall on someone else.
  - **It can't help the takes that need it most.** In base the failure isn't a tone: a white person is drawn where a
    Black dancer is. Darkening that face's skin would paint a white face dark. Not taken, not to be used on a recast.
- **skin60** (only the dark-skinned dancers' visible skin held at 0.6, hair and clothes free): fails. The model
  redraws the people around the held skin: in S2.2 all three come out light-skinned or white (lead4 a white man by
  593).
- **desc2** (desc with the descriptions matched to what Blender shows: dark brown skin said for each, lead4's hair dark
  grey, lane 4 described as a couple; `people`):
  - **S6.3: nobody lightened by eye.** follow4 is dark brown now (desc's light-brown is gone), follow0 a Black woman
    with an afro, lead4 and lead5 Black. The two flags are white hair drawn over lead4's and lead5's face regions.
  - **S2.2: follow4 and lead5 hold** (follow4 flagged at +1.58 stops absolute, +0.76 against the grade: lit like
    everyone in the take, the same dark-brown woman by eye). **lead4 doesn't:** for the first 1.1 s (521–553, from the
    first key, where Blender shows her in profile from behind) she is a light-skinned woman with white hair, then a Black
    woman with grey hair. The check flags it rightly (+4.41 stops, the order inverted on 8 of 10 samples).
  - Photographic, the people natural, as desc. The hand check agrees in both shots.
- **desc2+skin60**: no better than desc2. lead4's first 1.1 s is the same light-skinned woman.
- **desc2 on a second seed pair** (84 keys, 85 takes; `m5_skin_repeat`): the same picture. S6.3 holds by eye (its
  flags: follow0 at one sample where the Follow's head crosses her, two light faces covered). In S2.2 follow4 and lead5
  hold, and **lead4 is a white woman with a platinum bob for 521–609 (3 s)**, then a Black man. Her recasting is not
  the seed's.
- **desc2+pp** (the per-person lever, "regional prompting" by passes: each dark-skinned dancer in desc2's keys redrawn
  by a masked FLUX.2 pass on their own region, with a prompt naming only them, at 0.55): lead4 stays the same white
  woman (the init's face wins). At S6.3's last key it draws lighter men in lead4's and lead5's places. Worse than desc2.
- **desc2+pp80** (the same at 0.8, S2.2 only): the masked passes lose the people. follow4 becomes a pale, ghostly blur
  and lead4 a vague pale shape. Rejected at once.
- **Encoded** (they pass both checks; the eye fails their look, above): hold40 (S2.2, S6.3), hold60 (S6.3),
  desc+hold40 (S6.3), ref (S2.2, S6.3), desc+ref (S2.2, S6.3), each as `<take>_30fps.mp4` (the shot's draft audio) and
  `<take>_half_speed.mp4`, beside the take in `renders/m5/skin/shots/<shot>/`. No desc or desc2 take passes the check
  in both shots, so none is encoded.

### Commands

```
blender -b --factory-startup --python blender/m5_skin.py -- --figs              # -> config/m5_figure_skins.json
M5_PIN=scratch OMP_NUM_THREADS=2 blender -b --factory-startup -t 4 --python blender/m5_skin.py -- --shot S2.2 \
  --what depth,mask,final,skin --cast config/m5_cast.json --no-clones --no-hands --no-floor    # and S6.3, in parallel
.venv/bin/python -I scripts/m5/skin_recal.py run ; .venv/bin/python -I scripts/m5/skin_recal.py sheet
.venv/bin/python -I scripts/m5/skin_b.py prep
bash scripts/m4/comfy_up.sh m5skin
.venv/bin/python -I scripts/m5/skin_b.py keys --lever <L> ; .venv/bin/python -I scripts/m5/skin_b.py take --lever <L>
#   L in order: base desc hold60 hold40 desc+hold40 descv ref desc+ref desc+ic70 desc2 desc2+skin60 skin60
M5SKIN_SEEDS=m5_skin_repeat .venv/bin/python -I scripts/m5/skin_b.py keys --lever desc2   # and take: seeds 84, 85
.venv/bin/python -I scripts/m5/skin_b.py ppkeys --lever desc2+pp ; ... take --lever desc2+pp
.venv/bin/python -I scripts/m5/skin_b.py ppkeys --lever desc2+pp80 --shots S2.2 ; ... take --lever desc2+pp80 --shots S2.2
bash scripts/m4/comfy_down.sh
.venv/bin/python -I scripts/m5/skin_b.py check --lever <L> ; .venv/bin/python -I scripts/m5/skin_b.py sheet --lever <L>
.venv/bin/python -I scripts/m5/skin_b.py restore --lever desc --shots S2.2 --who follow4    # the last lever, once
.venv/bin/python -I scripts/m5/skin_b.py check --lever desc+restore --shots S2.2
.venv/bin/python -I scripts/m5/skin_b.py compare --levers base,desc,desc2,desc2+pp,hold40,ref,skin60
.venv/bin/python -I scripts/m5/skin_b.py encode --lever <L> --shots <shot>       # the takes that pass every check
bash scripts/manifest.sh
```

### The machine

- **Before:** GPU idle (291 MiB), 35 GB available, 113 GB free on disk. The rig agent's footwork planner was the only
  other job (one process, CPU); no other project's render, no music-deslop run.
- **Blender:** two builds in parallel, 324 s and 293 s, 3.2 and 3.3 GB each (21:39–21:45).
- **ComfyUI** (`comfy_up.sh m5skin`): up from 21:58. Lowest available RAM 23.5 GB, VRAM peak 32.0 GB, the guard never
  tripped. Stopped at 23:20, 1 h 22 min up: 92 FLUX.2 and LTX-2.3 jobs, 76 min of
  sampling. 34 GB available and the GPU at 291 MiB afterwards. About 1.4 h of the 3-hour box.
- **One stopped run:** a queue I started by mistake alongside another sent S2.2's first desc2 key to ComfyUI and was
  stopped at 22:40. Its image was never fetched. The prompt log has two `S2.2_first_desc2_s82.png` entries; the first
  (22:40:37) is the stopped one, the second (22:46:10) made the key.
- **Disk:** `renders/m5/skin/` about 0.4 GB, `assets/gen/m5/skin/` about 40 MB.

### For `ai_changes`

- **FLUX.2 [dev], route (b)'s keys as M4 has them** (denoise 0.6, the Follow's references, M4's keyframe prompt) on
  the M5 cast, S2.2 and S6.3: drew every class dancer in view as a white person in all four keys. follow4 (a Black
  woman) became a grey-haired white woman, lead4 (a Black woman with a grey bob, leading) a white man, lead5 (a Black
  man) a grey-haired white man, follow0 white where seen. LTX-2.3 kept what the keys drew. The keys also lit the dim
  hall far brighter than Blender's.
- **With each class dancer described in the keyframe prompt** (desc, desc2): the dark-skinned dancers drawn
  dark-skinned and photographic. The people still drift: lead4 drawn as a man at some frames (desc), and as a
  light-skinned white-haired woman for S2.2's first 1.1 s (desc2); grey hair drawn white; follow4 drawn light-brown
  when described as of mixed heritage (desc).
- **With the dark-skinned dancers held in the keys' denoise map** (hold60, hold40) **or their Blender crops as a
  reference** (ref): their skin kept, and their hair and clothes left render-like beside photographic white dancers;
  with the reference, much of the frame left render-like.
- **A tone restore** (the last lever, once, on desc's S2.2, follow4 only): her skin's L* lowered by a median 8.7.
  Not taken.
- **LTX-2.3 with the IC-LoRA at 0.7** (desc+ic70): no change to anyone's skin against desc.

### Open questions

1. **Take desc2 as route (b)'s standing prompt practice from M5 on?** Every shot's keyframe prompt would describe each
   class dancer in view as Blender shows them (skin, age, hair, clothes, where they are, couples as couples), with the
   check and the eye on every take. It holds the skin in S6.3 and for follow4 and lead5 in S2.2, on both seed pairs,
   but not S2.2's lead4.
2. **lead4 in S2.2.** On both seed pairs the first key draws her (a Black woman with a grey bob, seen in profile from
   behind) as a white woman with white hair. Her bob (`hair_val` 0.95) renders dark grey in Blender's dim light, and
   the model draws it white even when desc2 says dark grey; the white hair also lands on the check's face region. Try a
   darker grey in the cast (a hair pass, decisions 70's question 11), a first key at a frame where her face is seen, or
   both?
3. **The hold and the reference keep skin but leave only the dark-skinned dancers looking rendered.** Rule them out
   for the class, or hold every class dancer the same (an even, more render-like class) where a shot needs it?
4. **The check's six new gate flags** are its error (faces moved or redrawn by the take). Accept them as cleared by eye,
   or widen the face alignment further (it already moves big faces up to 1.5 head radii)?
5. **The check can't see a recasting where the take draws something else over the face** (the back of a white-haired
   head, a smear): 2 of the 8 lightened faces in the crowd research. Add a face detector on the take (to tell a face
   from hair), or keep the eye as the judge there (decisions 52)?
6. **A lightening bar of its own?** 0.4 stops and 4.5 L* (against 0.75 and 5) would catch b_s50's and b_s50p's man by
   the wall (a miss now), add nothing to the gate's takes, and flag 4 more faces in the crowd research. But b_s46
   would get one flag (E03b's follow, a light-skinned face lit a shade brighter, +0.72 stops). Take it, with b_s46's flag
   cleared by eye?
7. **`crowd_photo.still_checks`** (the crowd research's per-still test) still takes off the faces' median. It is
   parked with the research; fix it when the research resumes?
8. **The tone restore**: keep it in the toolbox for a held identity whose tone drifts, never for a recast? Or drop it?
9. **The keys light the dim hall much brighter than Blender** (the 2015 and 2025 looks), as M4's takes did. Not a skin
   matter, but it lifts the dark faces' surroundings and so the check's grade. For the M5 look pass?
