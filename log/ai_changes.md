# AI changes

Append-only. Anything the generator changed: words sung differently, sections added or dropped, structure, tempo.

## 1. 2026-11-20 — Title

- Suno titled the take "The Hands Don't" (the pre-chorus line); the song is "Sugar Push" everywhere else.

## 2. 2026-11-20 — Tempo and length

- The prompt asked for 92 bpm. Librosa's beat tracker on the drums stem gives 89.15 bpm through most of the song
  (production log 2); the swung groove makes the tracker unsure, so the M2 beat grid settles it.
- The take runs 259.28 s, the draft 255.24 s, with vocals from about 13 s to 252 s. The Cut list tab assumed about
  3:15 at 92 bpm, so lines run longer than its four counts each. The 75 shots are conformed to the take at M2.

Lyrics as sung, the whispered lines and the arrangement cues are checked at M1 (WhisperX on the lead and backing stems).

## 3. 2026-11-20 — Lyrics as sung (M1; pending the human's listen)

- "Cancel anytime" is whispered twice after chorus 1 (67.2 s and 73.2 s), not once. In the final chorus, one whisper
  falls under "Don't leave, don't leave anymore" (about 227.5 s) and one after it (234.6 s).
- The outro's "Sugar… push. Sugar… push." is not in the lead or backing stems; the outro repeats "The faces change"
  before "The hands don't". S12.1–S12.2 cue on those bars instead (M2).
- Possible changes heard by Whisper, for the human to confirm (production log 4): "the tapes" as "a taste" (Verse 1),
  "A day, a night" as "Late at night" (breakdown), and "March, twelve strangers" sounding like the date "March 12".

## 4. 2026-11-20 — Lyrics as sung, M2 (corrections to 3)

- Correction: there is no whisper under "Don't leave, don't leave anymore" in the final chorus. The backing there
  doubles "Don't leave" (heard as "Darling, darling" on its own); the final chorus has one whisper, at 234.58 s.
- The chorus 2 whisper is at 131.42 s and the bridge whisper at 207.30 s, in gaps after the lines (M1's first pass
  had put them at its windows' starts).
- Verse 3: "scrolling" four times, not three (both stems).
- Outro: "The faces change, / The faces change, the hands don't…" (one more "The faces change" than the brief).
- Tempo: not 89.15 bpm throughout (AI changes 2) but a drift from about 92 bpm at the start to 89–90 in the middle and
  89 after the break.

## 5. 2026-11-27 — M4 look test: what the generators changed (production log 36–37)

- **FLUX.2 [dev], the Follow's reference:** three of six takes (s41, s43, s45) have stud earrings despite "no
  jewellery"; five of six wear a henley rather than fig 17's collared shirt; every take has canvas sneakers with a white
  toe cap and striped sole, close to a well-known design, which the "plain sneakers" line removed only in some later
  stills. Her second reference image came out three-quarter length instead of head-and-shoulders.
- **FLUX.2 [dev], route (b)'s keyframes:** given the Blender frame as a reference image (v1), it copied the render (CG
  skin, the Blender figure's face); as a start image at denoise 0.8 it moved the couple apart and dropped the class. At
  0.6 (used) it kept the layout.
- **LTX-2.3, route (c):** S2.2 became a wide with a generic sway instead of a sugar push; S6.3's camera swings to a new
  viewpoint partway through; S8.4's stills put her in a dress, among rows of bald, mask-like cloned faces.
- **LTX-2.3, route (b) and the dial:** the S6.3 last keyframe meant to keep the same lead drew a different-looking man;
  at the first dial's weakest setting (guide 0.55) the model still drew no clones, merged hands or warping floor.

## 6. 2026-11-27 — M4 staged artifacts: what the generators changed (production log 39)

- **FLUX.2, the keyframe restyle at 0.6 (v1, rejected):** redrew the clones' faces apart, turned Lead 2's clone into
  a woman (the prompt's "bob" line) in S6.3, cut the Follow's hair in S8.4, and redrew the fused shapes as ordinary
  hands. The per-region restyle (v2: 0.55 on the clones' heads, 0.4 on the joined hands) kept them.
- **LTX-2.3, S8.4:** re-dressed the cloned follows toward the Follow's clothes (blue tops and jeans) mid-shot, and in
  "melt" drew the lead as another, photographic man mid-shot before the clone's last keyframe.
- **Both:** toe-capped sneakers from the people kit's shoe meshes, despite the plain-sneakers line (an M5 set fix).

## 7. 2026-11-27 — M4 staged artifacts, second pass, and the turn's direction (production log 39–40)

- **LTX-2.3, route (b) on S8.4 (every take before the fix):** drew the Follow's back where the rig has her front at the
  start of her tuck turn, so the turn ran mirrored (to her left or barely at all) instead of to her right (human
  interventions 23). With the corrected prompt and the depth guide alone it still did.
- **FLUX.2:**
  - the restyle of S8.4's frame 1740 also turned her back to the camera (the Blender frame is used as that key instead);
  - given one image as both the starting image and the reference, it copied it;
  - the head pass gave the cloned follows women's own faces rather than the one face.
- **LTX-2.3:** with the depth guide it still re-dressed one or two cloned follows in blue, despite the class's clothes
  in the prompt.

## 8. 2026-11-27 — M4: hands and facing against the rig (production log 41)

- **LTX-2.3 with the pose guide (S8.4 T2):** turned Lead 2 to face the camera, where the rig has his back
  three-quarters to it, so he leads the tuck turn with his right hand instead of his left (human interventions 24).
- **LTX-2.3, dial v2's 2025 step (S6.3):** stretched her arm out past him and broke the hold at 1481–1492.
- **LTX-2.3 with the depth guide (S8.4 staged v2 held, T1):** turned her body the rig's way but kept her face turned
  away, with hair and arm over it, through 1738–1747, where the rig shows her face.

## 9. 2026-11-28 — M4: the packed floor through route (b) (production log 44)

- **FLUX.2, the take's keyframes:**
  - v1 (only the mixed and main couples protected) redrew the crowd's layout and put the prompt's Follow and Lead 2
    on the nearest couple. v2's per-body map kept everyone.
  - Both seeds removed the projection screen and the arch's bulbs, redrew the frieze as a figurative relief, and
    darkened the outfits' tints toward black.
  - Seed 42 turned a frieze sconce into a round medallion.
- **LTX-2.3:**
  - drew patterned objects (lace, sash, a clutch) into joined hands, in both takes;
  - attempt 2 turned her to face the camera at 1716–1729, before the turn.

## 10. 2026-11-28 — M4: the packed floor through route (b), second round (production log 45)

- **LTX-2.3, both seeds:** drew lace-patterned patches into fast-moving joined hands at 4–7 m (E02a, W02a, around
  E04b), once onto a face. With keys every 16 frames and the hands at 0.3 in the keys, they come between keys.
- **LTX-2.3, seed 43:** turned her to face the camera before the turn, against every key. Seed 44, with her line
  dropped from the prompt and her Blender region in every key, didn't.
- **FLUX.2:** with the landmarks at 0.6, the room held: no change to the arch, screen, frieze, clock or lights. The
  people's lighter outfits survived.

## 11. 2026-11-28 — M4: the packed floor through route (b), third round (production log 46)

- **LTX-2.3 with the canny guide:** the lace patterns in fast holds turned into plainer smudges (grey, a ring-shaped
  highlight). The figures read harder-edged.
- **LTX-2.3 in two stages:** no lace patterns. The fast holds become pink fingerless smears (E02a, W02a over a
  face, E03a), fewer and shorter than single-stage.
- Neither changed the room, her facing or the mixed roles.
- **FLUX.2 with every body at 0.6 (parts B2–B3, found in the agent's review):** left the crowd's faces, hair and
  clothes close to the Blender render, so the takes keep its game-like look.

## 12. 2026-11-28 — M4: the packed floor through route (b), fourth round (production log 47)

- **The near-third rule** (our layout code, decisions 49's option (c)):
  - Eight couples redrawn, so no couple within 8 m of the entrance camera raises a joined hand above the shoulders
    or moves one faster than 1.5 m/s.
  - Slow, low two-hand holds remain.
  - The casting re-ran, so every couple's people changed.
- **FLUX.2 [dev] with the bodies at 0.85** (about 0.51 in effect):
  - redraws faces and skin tones and adds a little skin and fabric detail;
  - **lightens dark-skinned men's skin** (C0's follow, E02b's lead, likely E03b);
  - keeps people inside the guide's outlines (71% of edges);
  - at 0.9 it swaps people.
- **LTX-2.3 in two stages on these keys:**
  - softens the keys' detail into a blurrier CG look;
  - melts overlapping mid-floor figures into pink, white and purple masses;
  - turns C0's follow's face into a pink smear for about ten frames;
  - fast holds beyond 8 m still smear.
- **Confirmed in the agent's review:** at index 72, FLUX and LTX turned a dark-skinned man in a shirt into a pale,
  bald, bare-shouldered figure.

## 13. 2026-11-28 — M4: the packed floor through route (b), fifth round, and the skin check (production log 48)

- **b_s50** (FLUX.2 and LTX-2.3 at b_s46's settings on the restaged floor):
  - the crowd stays render-like and in its outlines;
  - fast holds beyond 8 m smear softly, and the near holds are clean;
  - one dancer's face (E03a's follow) is drawn turned away under her hair at 1748–1756;
  - two unprotected people round the floor are redrawn: the perimeter man bal_crowdp_26 as a different man in a
    cap, a shade lighter, and the seated bald man's scalp darker.
- **b_s48, measured by the new skin check:** five dark-skinned dancers' faces lightened by 0.86–1.37 stops
  (6–9 L*).
- **b_s46:** no face past the bar; the darkest is a shade lighter.

## 14. 2026-11-28 — M4: the packed floor through route (b), the decision aid (production log 49)

- **With the people round the floor protected in the keys (b_s50p):**
  - FLUX.2 keeps the seated bald man's scalp and the man by the wall close to Blender. That man is no longer
    redrawn as a different man in a cap.
  - LTX-2.3 still makes the man by the wall a shade lighter and pinker (+0.69 stops median, up to +0.9 at
    1748–1788), under the skin check's bar.
  - The rest as b_s50: E03a's follow's head turned away with a smudge at 1748–1756; fast holds beyond 8 m softly
    smeared, W04a's partner's sleeve into a mauve pattern.

## 15. 2026-11-28 — M4: the packed floor, stills at the turn key: tiled FLUX keyframes on the render and on a camera-real shot (production log 50)

- **FLUX.2 [dev] tiled keys, bodies at 0.75 and 0.85** (effective 0.45 and 0.51, people 3.5 times the key's size):
  - **Layout:** held, and every person in place.
  - **Look:** kept the render's.
  - **Skin:** on wide_entrance at 0.85, lightened one dark-skinned woman's face (E02a's follow).
  - **Focus:** sharpened faces the camera-real shot had defocused.
- **FLUX.2 tiled keys at an effective 0.75 on the bodies (F\*):**
  - redrew a light-skinned woman as a different, paler, red-haired woman (W04b's follow);
  - turned a man in shadow into a different, older, lit man (W07a's lead);
  - began to fuse a raised hand.
- **FLUX.2 one pass at b_s50p's settings on the camera-real frames (E):** close to the Blender frame, as on
  wide_entrance.

## 16. 2026-11-28 — M4: the packed floor, FLUX.2 [dev] as an editor on the tiles (production log 51)

- **FLUX.2 [dev] edit, the Blender tile as reference from empty noise (V1):**
  - on `wide_entrance` tiles, drew a new crowd: a flash-lit photograph of other, mostly older people, in the colours
    the prompt named, nobody in place;
  - in her tile, moved the camera to floor level;
  - on `balcony_28` tiles, kept positions but relit and recoloured everyone, with faces redrawn.
- **FLUX.2 edit with the render's latent at 0.75 (V2):** returned the render, everyone in place, slightly brighter.
- **FLUX.2 edit with "change nothing else" (V1L):**
  - kept positions, but relit everything flat and bright, saturated colour and dropped the haze;
  - redrew some faces as other people and lightened or darkened many;
  - in both of her tiles, pasted the Follow's reference in as a new, large woman facing the camera, replacing a
    dancer on `wide_entrance`.

## 17. 2026-11-28 — M4: the packed floor, FLUX.2 from noise under the Fun ControlNet Union (production log 52)

- **FLUX.2 [dev] with the Fun ControlNet Union (2602) from empty noise:**
  - **Depth, edges, and pose with depth (strength 0.75)** drew photographs of a dance in an old ballroom with people in
    the Blender people's places and holds. Each person was recast: sex, age, hair, clothes and skin tone taken from
    the prompt's list in no fixed order, lightening about half the dark-skinned dancers checked and darkening some
    light-skinned ones.
  - **The hall** was redrawn as a different, more ornate ballroom, and some far dancers as wall.
  - **Pose alone (0.75)** was ignored: its own crowd in closed embraces and its own framing. At 1.0 it was followed on
    one balcony tile.
  - **With the Follow's references** it drew a different woman at her place (not pasted in large, as in C2).

## 18. 2026-11-28 — M4: the packed floor, FLUX.2 under depth from a blurred colour source (production log 53)

- **FLUX.2 [dev] under the Fun ControlNet Union with a blurred Blender tile as the init at denoise 0.92 (E1),** or as
  a tile-mode control (E2):
  - kept the near, well-lit dancers' tone, hair and clothes in place on `wide_entrance`;
  - drew the hall's dim, warm light;
  - replaced the far dancers' heads with strings of bulbs, and the screen and arch with another hall's wall;
  - on the hazy `balcony_28` tiles, still lightened about half the dark-skinned dancers.
- **With the landmarks held in the init and a map (E1H):** kept the screen and the arch's bulb columns; the far crowd
  under them was redrawn with light-skinned faces where Blender's are dark.

## 19. 2026-11-28 — M4: the packed floor, a clean colour source, held landmarks and a reference across keys (production log 54)

- **FLUX.2 [dev] under the depth control, from a clean colour source** (no haze, each person's skin painted with
  their own tone, blurred) at denoise 0.92:
  - drew nearly the same pictures as from D2's hazy source on the same seed;
  - tone held for the near, lit dancers on one seed of two;
  - on the other seed, two near-middle dark-skinned dancers were drawn as light-skinned men;
  - on the hazy balcony and the 4× far rows, about half the dark-skinned dancers were drawn light-skinned, which ones
    depending on the seed.
- **With the landmarks held (E1H):** drew our hall's arch, screen and string lights photographically.
- **At denoise 0.85:** tone held better (no dark-skinned face flagged on the balcony after the haze), but a smeared,
  soft image.
- **At 1736 with the 1720 output as a reference image,** FLUX kept every near person's sex, age, hair, clothes and tone
  16 frames on. One dark-skinned man's face (E06a's follow) came out waxy and lumpy.
- **At 1736 without the reference,** 5–6 of the 10 near people became different people, with sex and skin tone
  changing.

## 20. 2026-11-28 — M4: the packed floor, LTX-2.3 between chained photographic keys on one tile (production log 55)

- **FLUX.2 [dev] keys chained by reference** (each key given the previous key, or the first, as a reference image):
  - the third key, 32 frames on, drew semi-transparent ghosts where the reference had people, and built up grain and
    colour noise;
  - without a reference, the same key was clean but every person was recast.
- **LTX-2.3 in two stages** between those keys on one 1216 px tile, under the Blender depth:
  - from 1720 to 1736, photographic footage with the people kept and their motion following the rig;
  - from 1736 to 1752, the middle rows ghosted and morphed into the faulty last key, with two skin flashes on one
    seed.

## 21. 2026-11-28 — M4: the packed floor, LTX-2.3 from one photographic key (production log 56)

- **LTX-2.3** in two stages on one 1216 px tile, under the Blender depth, from one photographic key:
  - kept the clearly visible near dancers the same people with steady skin for 33 frames (both seeds) and 65 frames
    (one seed of two);
  - on the other seed, abandoned the key within 8 frames for a brighter scene of other, lighter-skinned people;
  - redrew partly hidden dancers as different people within 4–16 frames on every take;
  - kept the held hall (screen, arch) and the invented left wall unchanged over 65 frames.

## 22. 2026-11-28 — M5: the photographic crowd, research part 1 (production log 64)

- **FLUX.2 [dev] under depth control, from the bed's colour source** (part D3's E1H on the whole frame):
  - kept the hall's landmarks (clock, arch, screen, chandelier, string lights);
  - drew an older, mostly white crowd on every one of 8 seeds, with most dark-skinned dancers drawn light-skinned,
    the recast class dancers included (class:lead1, class:follow4);
  - with each person's skin held, a sharper source or the mix said in the prompt, the same.
  - At a 0.45 skin hold the tone stayed, as a flat painted patch with a cut-out edge.
- **FLUX.2 chained keys:**
  - with the previous key as a reference image, or each person's crop on a sheet, recast the middle rows and drew
    ghosted, semi-transparent figures (R0, WR, PR);
  - from a warped first key, kept the people. Held at 0.46 or lower, it copied the warp's cut-out outlines (WI50,
    WIR50). Chained key on key with per-channel light, it drifted to saturated reds and other people (WJ70i). With the
    borrowed surfaces held, it smeared them (WL45i, 1768–1784).
- **LTX-2.3 between WL45i's keys:** kept the front and most middle rows to frame 64, softening and reddening from
  about frame 40; joined hands smeared and blotchy.

## 23. 2026-11-28 — M5: skin tone under route (b) on the M5 cast (production log 66)

- **FLUX.2 [dev], route (b)'s keys as M4 has them** (denoise 0.6, the Follow's references, M4's keyframe prompt) on
  the M5 cast, S2.2 and S6.3:
  - drew every class dancer in view as a white person, in all four keys:
    - follow4 (a Black woman) as a grey-haired white woman;
    - lead4 (a Black woman with a grey bob, leading) as a white man;
    - lead5 (a Black man) as a grey-haired white man;
    - follow0 white where seen.
  - LTX-2.3 kept what the keys drew.
  - The keys also lit the dim hall far brighter than Blender's.
- **With each class dancer described in the keyframe prompt** (desc, desc2): the dark-skinned dancers were drawn
  dark-skinned and photographic. The people still drift:
  - lead4 drawn as a man at some frames (desc), and as a light-skinned, white-haired woman for S2.2's first 1.1 s
    (desc2; 3 s on the second seed pair);
  - on the second seed pair, lead4 drawn as a young Black man in S2.2's last key, her grey hair moved onto follow4: a
    woman leading a woman became a man leading a woman (lead agent's review);
  - grey hair drawn white;
  - follow4 drawn light-brown when described as of mixed heritage (desc).
- **With the dark-skinned dancers held in the keys' denoise map** (hold60, hold40) **or their Blender crops as a
  reference** (ref): their skin was kept, but their hair and clothes were left render-like beside photographic white
  dancers. With the reference, much of the frame was left render-like.
- **A tone restore** (the last lever, once, on desc's S2.2, follow4 only): lowered her skin's L* by a median 8.7. Not
  taken.
- **LTX-2.3 with the IC-LoRA at 0.7** (desc+ic70): no change to anyone's skin against desc.

## 24. 2026-11-29 — M5: S2.2's lead4, the key screen (production log 69)

- **FLUX.2 [dev], desc2's keys of S2.2 on 8 more seeds (86–93):**
  - drew lead4 (a Black woman with a grey bob, leading a woman) as a man at 12 of 16 keys, one of them a white man
    (87);
  - on 2 seeds lane 4 became a man leading a woman, with lead4's grey hair put on follow4;
  - drew lead5's place as a white person at 3 first keys;
  - drew the main couple's Lead (white) as a Black man (87, 91), and as a white woman with lead4's grey bob (90);
  - held follow4 at every key.
- **The same with lead4's hair darkened in the source frames (hair, 86–89):** the keys came out within 1–3 grey levels
  of desc2's on the same seed, except seed 87's first key, where a young Black man replaced desc2's white man.
- **With her hair darkened and described as black (hairw, 86–93):**
  - she was held at both keys on seed 88 (a Black woman with a black bob), but those keys also bent and crossed the
    Follow's arms in the hold;
  - she was held at one key on 92 and 93, and drawn as a man at the rest;
  - her black bob was put on the main Lead (90), and the Lead was drawn as a Black man (87, 91).
- **LTX-2.3 from a mixed key pair (seed 93's first key, seed 92's last), desc2 and hairw:**
  - held lead4 as a woman leading follow4 through the take, the main couple unchanged;
  - in both, the instructor's and lead6's places held younger, differently-skinned people (lead agent's review).
- **S6.3's desc2 takes (83, 85), looked at again:** lead4 was drawn as an older man early on (83), and lane 4 as a man
  leading a grey-haired woman at the end (85).

## 25. 2026-11-29 — M5: a photographic reference per class dancer, S2.2 (production log 70)

- **FLUX.2 [dev], working portraits of four class dancers** (img2img from their own Blender render, described as
  cast):
  - "dark brown skin" drew the three dark-skinned dancers one band lighter than their skin textures (face L* 35–46
    against 30–31); "deep dark brown skin" drew them at it;
  - at denoise 0.7 it kept the frame's edge through the instructor (a hard vertical cut, or half of her); at 0.85 it
    drew her whole;
  - one of lead4's three portraits had a second woman in it.
- **FLUX.2 [dev], S2.2's keys with those portraits as references (seeds 98–101):**
  - drew lead4 (a Black woman leading a woman) as a man at 9 of 12 keys, mostly in lead5's striped shirt or as a
    Black man with an afro;
  - put lead4's grey hair on follow4 (drawn as an older light-skinned woman, 3 keys) or at lead5's place;
  - drew lead5's place as someone else (a woman, a grey-haired person or a white man) at 9 of 12 keys;
  - never drew the instructor (4 mid keys);
  - drew lead6 (an East Asian man) as a woman at all 4 mid keys;
  - drew the main couple's Lead (white, in his fifties) as a young Black man (seed 100, two keys) and as a man in his
    thirties (99, 101).
- **LTX-2.3 from the mixed keys (98's first and mid, 101's last; seed 102):**
  - recast follow4 as a light-skinned young woman (565–573 with the mid key, 565–605 without);
  - drew lead4 twice at 587–599 with the mid key;
  - changed the Lead's age where the keys' Leads differ (around 581 with the mid key, by 533 without);
  - didn't draw the instructor or lead6 as cast.
- **FLUX.2 [dev], masked per-person passes with each dancer's own portrait (the probe, seed 98, 0.7):**
  - redrew lead4 as cast at the last key, with a sequined skirt she doesn't wear;
  - left lead5 a white man;
  - at the mid key, turned lead5's place into a person in pink and didn't draw the instructor.
- **Our prompts, not the generator:** desc and desc2 (production logs 66 and 69) asked for white people at four East
  Asian dancers' places (follow5, follow6, lead6, the instructor). Corrected (decisions 78).

## 26. 2026-11-29 — M5: the screen with true descriptions, S2.2 and S6.3 (production log 72)

- **FLUX.2 [dev], desc2's keys with the corrected descriptions (people v3; S6.3's partners after rotation 1), S2.2
  and S6.3, seeds 103–110:**
  - It drew lead4 (a Black woman of about 55 with a grey bob, who leads a woman) as a man at 23 of 32 keys, one of
    them a white man (S6.3 last, 106).
  - At S2.2's first key it drew her as a light-skinned woman with a grey or brown-grey bob on 4 seeds (103, 105,
    109, 110). At S6.3's first key on 105 it drew her with light-brown skin.
  - It moved her grey hair onto follow4 (S2.2 last, 103 and 107), onto the main Lead (S2.2, 104 both keys), and
    onto follow5's place (S6.3 last, 103).
  - It drew lead5's place (a Black man in his forties) as a woman at 11 of 32 keys. Four of them were light-skinned
    (S2.2 first 107 and 108, S2.2 last 110, S6.3 first 106), and a fifth light-to-medium (S6.3 first 108). It also drew
    his place as a light-skinned man at 2 keys (S6.3 first 103, last 106).
  - It drew follow5 (an East Asian woman) as a Black woman (S6.3 last, 104 and 106) and as a Black man (107).
  - It drew lead3 (a white man in his fifties, in a black suit) as a Black man at 4 S6.3 keys, light-brown at 1, and
    younger or as someone else at 6.
  - It drew follow0's place (a young Black woman, far back) as an older white man (S6.3 last, 105) and lighter (110).
  - It drew S2.2's main Lead (a white man in his fifties) as an older white woman with a grey bob (104 first), with
    a grey bob (104 last), as a Black woman with a grey bob holding the Follow's hand (108 last), as a Black woman
    (109, both keys), and as a younger light-brown-skinned man (103, 110).
  - It replaced the Follow with a woman with short dark curls (S2.2 last, 108), and gave her follow4's ponytail (S6.3
    first, 104).
  - It drew a slight, young-reading figure in a pink dress far back (S6.3 first, 104), and follow4 as a girl or very
    young woman (S6.3 first, 105). Neither key was used.
- **LTX-2.3, S2.2 from 106's two keys (seed 111):**
  - It turned lead4 from a Black woman with a grey bob into a young Black man between about 581 and 605, leading
    follow4 to the end.
  - It drew lead6's place (an East Asian man in his sixties) as a young light-skinned woman in a white T-shirt and
    shorts, and the instructor's place as a young man in white.
  - From about 605 it drew lead5's place as an older grey-haired man in a pale checked shirt.
- **LTX-2.3, S6.3 from 110's first key and 109's last (seed 111):**
  - It kept the keys' Black man at lead4's place throughout, leading the grey-haired woman at follow5's.
  - It kept an older Black woman at lead5's place at the start.
  - It turned lead3's head away from the camera where Blender faces it (1472–1504).

## 27. 2026-11-29 — M5: lever (a), the per-person pass, S2.2 and S6.3 (production log 73)

- **FLUX.2 [dev], masked passes on lead4 with her portrait as the only reference (seed 112), the full key:**
  - At 0.85 it erased her at 10 of 14 passes, painting the room, a wall or a small far-off figure in her place, and
    drew her from behind at the other 4 (S2.2's last keys).
  - At 0.75 it kept the key's white woman (S2.2 first 105), kept a man or erased her (S6.3), drew her from behind in
    new clothes (S2.2 last 106), and drew her as cast but in a navy vest over plaid (S2.2 last 104).
  - It drew small, young-reading figures in her place at 6 passes.
- **The same on a crop upscaled to about 1 MP:**
  - At 0.85 it erased her or left a floating arm at 10 of 14 passes, three of them with a small young-reading figure.
    It drew a small young-reading figure in her place at 1, a man at 1, and her look as cast but at the wrong height
    or pose at 2.
  - At 0.75 it drew her as cast in her green shirt at 5 of 6 S2.2 passes, and drew a Black man in her place at all
    8 S6.3 passes.
- **FLUX.2 [dev], a masked pass on the Lead's head and shoulders (no reference):**
  - At 0.75: a white man of about fifty with curly dark hair, in profile.
  - At 0.85: his head turned to the camera (full), or a small man inside his outline (crop).
- **LTX-2.3, S2.2 take 1 (106 → 104 fixed):**
  - Kept lead4 a woman leading follow4 throughout.
  - Changed her shirt from green to a navy vest over plaid at about 569–581.
  - Changed the Lead's hair from grey to brown between the keys.
- **LTX-2.3, S2.2 take 2 (106 → 106 fixed):**
  - Kept lead4 a woman in her green shirt leading follow4 throughout.
  - Drew lead5 younger, without glasses and lighter (medium brown) at 541–573, and as an older grey-haired man from
    about 605.
  - Turned the Lead's head further from the camera than Blender at 609–625.

## 28. 2026-11-29 — M5: S2.2's take seeds screened, and lead5's pass (production log 75)

- **LTX-2.3, S2.2 from lever (a)'s best pair:**
  - Seed 115 drew lead5 (a Black man in his forties) as a younger, lighter man without his glasses at 541–573.
  - Seed 116 drew follow5 (a light-skinned East Asian woman, an older woman with a grey bob in the keys) as a
    dark-skinned woman in a mauve top with a bun at 601–621, a double of follow4.
  - Both kept lead4 a woman leading follow4.
- **FLUX.2 [dev], lead5's crop pass with his portrait:**
  - Pass seed 112 drew a man of about 25 in a navy patterned shirt at the first key, and a light-skinned woman with
    auburn hair in a floral top at the last.
  - Pass seed 113 drew him as cast at the first key, but lit (+1.17 stops). At the last key it drew a man of about
    30–35 with glasses in a beige shirt, his lit face turned to the camera where Blender sees the back of his head
    (+2.98, drawn light).
- **LTX-2.3 from the lead5-passed keys:**
  - Seed 117 (both keys passed) drew lead5 young and light-medium brown from 541 to the end, and recast follow5 as at
    seed 116.
  - The first-key-only pair on seeds 115 and 116 drew lead5 lighter at 541–573, and recast follow5 at seed 116.

## 29. 2026-11-29 — M5: the look test on S4.2, S3.2 and S2.2 (production log 95)

- **FLUX.2 [dev], the keys:**
  - v1 drew the class's descriptions onto the couple wherever they shared a side of the frame:
    - S2.2: the Follow as an older Black woman with grey hair;
    - S3.2: Lead 2 as a Black man;
    - S4.2: her navy sleeve as a mauve top, his arm dark-skinned.
  - v2 (S4.2) drew his hand brown at three of four keys.
  - v3 kept the couple, except S2.2's last key on 118 (the Follow as an older white man with white hair).
  - Undescribed, lead3 was a different man at every S3.2 key. Described (v4), he held at 118 but got younger.
  - S2.2's Lead 1 (cast in his fifties) was drawn about 30–45 at every key.
- **LTX-2.3, S4.2:**
  - drew real hands in a clasp throughout, his hand closing over hers from above (122, 123) or hooked into hers (124),
    where the rig rests her hand in his palm;
  - rearranged the first key's hands within 1–2 frames (1516–1520);
  - drew his hand ruddier than hers (122, 123);
  - drew a light-skinned adult in the gap behind his back where Blender's frame is dark (a woman in pink, 122; a man
    in grey, 123).
- **LTX-2.3, S3.2:**
  - drew the meeting of the hands without fingers passing through palms, and a ring on her hand;
  - drew follow_E08a (a young Black man) as a light-skinned young man (all three seeds), follow_C3 lighter (122), and
    lead5 as a light-skinned woman (124);
  - made lead3 younger over the take.
- **LTX-2.3, S2.2:**
  - drew lead4 (a Black woman with a grey bob in green, who leads) as a man in a dark suit at 569–581 (all three
    seeds);
  - drew lead_E11b (122) and lead_E13b (123, 124) lighter;
  - drew a dancer in a skin-toned top that reads bare-chested (122);
  - left a dark object on the floor that slides with the camera (122, 124).

## 30. 2026-12-01 — M5: the second look test, S4.2 and S3.2 (production log 128)

- **FLUX.2 [dev], the keys:** clasps in place of the cup (S3.2's plain keys, S4.2's last on 128); a signet ring on her hand where it was named on his; hands drawn where none is in frame; lead3 as an East Asian man (127 and 129), and in lead6's T-shirt with a dark arm (S4.2, 127); follow4 as an older white woman (1207, 130); follow6 white-haired.
- **LTX-2.3, S4.2:** lead4 (a dark-skinned woman who leads) as a light-skinned young man (131) and a bearded man (132); follow5 in pink shorts (131, 132) or a skin-coloured top that reads undressed (133); a man in blue light in a dark gap (131); a dark-skinned woman of 40 as a fair-haired figure in a smock who could read as a girl (132: failed on the doubt).
- **LTX-2.3, S3.2:** follow_E08a, lead_E08a, lead_E09a and lead5 drawn light on all three seeds, follow4 light at 1263 (131, 133), follow5 as an older white man at 1207; her back turned at 1239 to 1261 (132, 133) and her face missing at the turn's end (131, 133); fingers fused in the raise; a white patch on her wrist and dark red between the hands (133: the wound rule).

## 31. 2026-12-30 — M5: the melt in the look, S8.1 to S8.4 (production log 250)

- **Wan 2.2, the stills:** nearly everybody as East Asian, the white copies and the Follow alike (first round, not used); the crowd in several colours instead of one couple's clothes (S8.1, first round); the Follow in the copy's red T-shirt (S8.2, 4568, both rounds; mended); clocks at other hours; the exit sign green; suits as cardigans; "Sponsored" as "Sponsered" and as garble.
- **LTX-2.5, S8.4:** her face as a blotched mask while she comes round (4913-4917; mended).

## 32. 2026-12-30 — M5: the breakdown in the look, S9.1 to S9.9 (production log 251)

- **Wan 2.2, the stills:** no rain (S9.1) and raindrops like snow, also on the drapes (S9.3, first round); the DJ about 45 (S9.6, first round) and about 65 (second); strangers in the far rows of the copies, a red-haired woman, blue jeans, and the man in front some fifteen years older than in the still before (S9.2, 5108; mended); small faces smeared as if with glasses (S9.5; mended); the camcorder's red lamp white (mended); "Sponsored" as "Sponsoned"; the status page as garble (replaced).
- **LTX-2.5, S9.5:** the lamps still on after the blackout (replaced from 5346).

## 33. 2026-12-30 — M5: S8.3 again, other men's heads (production log 253)

- **Wan 2.2, the stills:** asked in words alone for a silver-bearded, a bald and a long-haired blond man, it kept our render's short dark hair every time (one got a moustache). With the guides changed: the exit sign as a pink spot on the silver man's brow (4689; toned down), green in one still; other people in the far rows, not used.
- **LTX-2.5:** a thin fitting on the wall that stood on the bald head like a spike (evened out); blue-green boxes under the balcony (mostly outside the part used).

## 34. 2026-12-30 — M5: S8.3, mistakes kept on purpose (production log 254)

- **LTX-2.5, kept:** the beard and hair coming and going, the wisp on his lip, his collar and lapel changing, a wire edge on his jacket, the exit sign without letters, the poster's picture changing.
- **Not used:** a grey take (the guide at .55), a green and a pink exit sign, a stranger by the coats (B only).

## 35. 2026-12-30 — M5: the bridge's hand, S10.6 (production log 255)

- **Wan 2.2:** the signet drawn as a black stone at 6225 and as a plain band at 6253 (first round; not used); wool, sleeve buttons, a cuff and arm hair of its own, kept.
- **LTX-2.5:** the ring changing from one into the other on the way (first take; not used).

## 36. 2026-12-30 — M5: the final chorus (production log 256)

- **LTX-2.5:** S11.3's partner loses the lower half of his jacket and gets jeans while he is the other man, and keeps them (kept); a gap beside her thumb in S11.3ak4 like a hole (filled).
- **Wan 2.2:** a copy in a bright yellow shirt in S11.1 (recoloured); garbled exit sign, notice and "Sponsored" (kept); looser stills turned the copies into different people and her hair black (not used).
- **FLUX.2 [dev]:** the dust as a hard crust with cobwebs on the wall (softened, 72 %, only on the coats).

## 37. 2026-12-30 — M5: the ending (production log 257)

- **LTX-2.5:** the partner's hands as one light lump and red streaks beside his sleeve in S12.1's first take (made again); the window's blue light turned amber in the wide (put back); one long and one short sleeve on the T-shirt, dark hands under pale cuffs, a bit of tie on the last partner (kept: 2026).
- **Wan 2.2:** extra fingers on the joined hands in the looser stills (not used); his palm paler than our render's (hue drawn back towards it).

## 38. 2026-12-30 — M5: the opening and the man in the T-shirt (production log 258)

- **Wan 2.2:** another woman and a striped jacket in S1.3's looser stills (not used); bright blue shoes on her (ours put back); a brass coat stand and a black and yellow floor (ours mixed back in); pale arms on brown hands (made one colour).
- **LTX-2.5:** other people in the hall seen through the door; the envelope bigger than ours (both kept).
- **Our own finishing:** a couple averaged into a ghost, a dim wall crushed to black (both mended).

## 39. 2026-12-30 — M5: the bridge by Codex (production log 259)

- **Codex:** two dancers drawn by the laces, a wrist held in the other hand, a bead of sweat, dark red nails, curls and hoop earrings, two-tone shoes: its own additions, kept. Red strokes on the hands, an arm too long and a badge-like toecap from its first pass were taken out in the second.

## 40. 2026-12-30 — M5: the bridge over film (production log 263)

- **FLUX.2 and LTX-2.5** (the guide film only): a second woman at the left edge of S10.6 (painted out); a sixth nail-like sliver behind the fingers in S10.2 (Codex left it out).
- **Codex:** the bead of sweat is gone; her second hand lies over the first instead of around its wrist, as in the film.

## 41. 2026-12-31 — M5: the phone shot (production log 265)

- **FLUX.2** (the guide still, so the guide film and the drawing too): she reads the phone with both hands; the prompt had her other arm out of sight. Kept: it is how people hold one, and the letting go helps the lift.
- **Codex:** her lips part around 6033-6039, as if she answers. Kept.

## 42. 2026-12-31 — M5: the sugar push from the side (production log 268)

- **Wan 2.2:** his hair grey in one still and blond in another (tinted brown); her jeans khaki at the hip in the new first still (tinted blue); a key chain on her belt (ours put back); the seated people at the back in other clothes than ours (kept).
- **LTX-2.5:** her blue jeans greenish below the knee in both takes (colour drawn back to blue, `scripts/m5/denim.py`); a man's head in the background as a pale ball with dark hollows, 1885-1907 (painted out; the man is missing there).
