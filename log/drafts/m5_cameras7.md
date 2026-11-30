# M5 stage 2, seventh pass (follow-up to the sixth): decisions 115-117 (draft for the logs)

Agent draft, 2026-11-29, for the lead to fold into the production log, AI changes and decisions. Nothing is committed; no
generation; no other agent's files touched. The rig is at a28815b (round 38: `rackside`, E04b's coat mime; the grip off).
Every other span's joints are unchanged: the config's hashes match.

## What met and what didn't

- **The full plan:** 78 shots, no hard fails. Rule 2 passes 48 with 0
  failing and 30 exempt; crew space passes 78 of 78;
  required motifs 9 with 0 failing. Only these shots changed against
  96c7177: S4.7, S4.7a, S4.7b, S5.3, S5.6, S5.7, S6.9, S7.2, S11.8 (cameras) and S5.5 (the doorman in its crew check).
- **Whispers (decisions 116):** all five pass depth, outline and kiss at every words frame in the geometry.
  - **By eye, from a mannequin still of a words frame, they don't all read.** S6.9, S7.2 and S11.8 look down at 42-45°: his
    face is toward the lens above her head, with a visible gap, but no profile, and her face isn't readable. S4.7 and S4.7b
    are small top-down frames (head radius 60 px) and read as a couple seen from above, not as a whisper. I don't propose
    taking them without the rendered frames being looked at.
  - The tests are of points and discs. From steep angles they can pass where his lips are hard to see, and I can't tell by
    number whether a frame looks like a whisper.
  - In pass 7's S4.7, his mouth is at her ear in 17 of 39 words frames; S4.7b 22 of 42; S6.9 25 of 41; S7.2 18 of 38;
    S11.8 23 of 39 (mouth to ear within one head radius in frame).
  - **S4.7, S4.7b: the tight close fails rule 2.** At her head radius 150-260 px, every camera that passes the tests has no
    dark-skinned dancer in view. Below 57 degrees (S4.7b) or 60 degrees (S4.7) no camera passes every test; the couple
    turns 109 degrees during S4.7b's words and 173 during S4.7's. Fewest failing words frames at 42 degrees: 12 of 39
    (S4.7) and 7 of 42 (S4.7b); at 54 degrees: 7 and 1.
  - The cameras that pass are looser (head radius 60 px): S4.7 at 66° and S4.7b at 60°, raised, with rule 2 at 100%.
  - Moving or turning the camera with the couple wasn't tried. It would need to turn 109-173° in about 1.3 s.
- **S11.8 (C42):** two clone couples' heads were in front of hers, not one (`clone_follow_E03a` in 3 words frames and
  `clone_lead_E02a` in 4 of the sampled ones). Both couples are cleared: E02a and E03a. Her partner, lead1, is not.
- **S4.7a (C38): met.** South balcony at (-5, -13.4, 5.8), 28 mm: the camcorder in frame with margin, its line clear of the
  set, and the floor whole with the Follow inside the frame. Its side changed from the -X mezzanine rail: there the railing
  or the frame's edge crosses her. The red light is about 2 px wide at 1280 (a 5 cm light 30 m off), so a viewer may not
  see it. A one-beat insert with a letter suffix stays an option; I haven't added one.
- **S5.3 (C46): met, with limits.** Raised at (9.6, -13.2, 3.4), 76 mm. A ray test against the real set (the coat, the
  envelope, the rack's other coats, the podium, the people) finds the coat in view at 67% of the points sampled (33% in the worst frame) and the envelope
  in 5 of 7 sampled frames. She stands in front of the coat and the camera sees it at 63° from its front. No camera within
  60° shows more than 65% of it. Nobody covers her hands, the coat or the handle's points (A23 holds).
- **S5.2 and S5.6: met.** S5.2 has `rackside` in view in every sampled frame (rule 2 100%). S5.6 moved to the +X corner
  (9.6, -15.4, 1.7), 68 mm: rule 2 100% (E04b), her face front at the keys, the door in frame, 2.2 m to the doorman.
- **The doorman (C45):** now a person at his mark (the instructor's standing joints moved there) in the door scene's crew
  check, raster and stills, and never hidden. S5.7 moved to (9.6, -15.6, 2.6). S5.6 and S5.7 are 2.2 and 2.3 m from him,
  S5.5 2.1 m, S5.3 2.4 m. He is in the door scene's check only.
- **S12.1, S12.2, S12.2a (C44): one side.** All three stand on the +Y side of lane 1's line, as does S12.3. S11.8 is now
  +Y too (its camera moved). So the run S11.8, S12.1, S12.2, S12.2a, S12.3 keeps one side. By the lead-follow line
  instead of the slot's line, S11.8 and S12.1 are mixed across their frames because the couple turns.

## Whispers: the fewest failing words frames by camera elevation (every bearing and distance)

The lowest elevation where any camera passes depth, outline and kiss at every words frame: S4.7 60, S4.7b 57, S6.9 45, S7.2 42,
S11.8 42 degrees. At 0-12 degrees: S4.7 18 frames fail, S4.7b 15-17, S6.9 13-14, S7.2 12-14, S11.8 11-12. At 30 degrees: 15, 13,
10, 9, 8. At 42 degrees: 12, 7, 5, 0, 0. At 54 degrees: 7, 1, 0, 0, 0.

## Whispers: the search

`--whisper7` (new): every camera in the hall (20 elevations, 90 bearings, 9 distances), his mouth, her head middle and the
tests at each words frame; then crew space, rule 2 and the raster on the best of each elevation band. The mouth is nose +
4.5 cm along the eyes' midpoint to the nose, for him and (for the kiss tests) for her. Crew space for a camera above
3.5 m is measured in 3D to the joints, as the plan does. It had been plan-only in the whisper search.

| Shot | Cameras | Clean on the tests | Pass every rule | Taken: position | Lens, elevation | At her ear | Crew | Rule 2 | Her face |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7 | 14274 | 3714 | 1 | [-0.594, -3.553, 4.211] | 38.9 mm, el 66°, head radius 60 px | 17 of 39 | 2.8 m | 100% | 79% |
| S4.7b | 14276 | 3896 | 13 | [1.416, -0.197, 6.142] | 70.1 mm, el 60°, head radius 60 px | 22 of 42 | 4.58 m | 100% | 37% |
| S6.9 | 14351 | 2708 | 166 | [2.314, -4.45, 3.619] | 71.4 mm, el 45°, head radius 110 px | 25 of 41 | 2.86 m | 100% | 41% |
| S7.2 | 14354 | 2174 | 166 | [1.801, -3.163, 3.905] | 80.9 mm, el 45°, head radius 110 px | 18 of 38 | 2.71 m | 100% | 63% |
| S11.8 | 14349 | 2998 | 161 | [2.936, -3.88, 4.175] | 95.2 mm, el 42°, head radius 110 px | 23 of 39 | 2.61 m | 100% | 44% |

The words frames that fail each test, with pass 6's cameras on the same tests (every words frame; "not at her ear" lists
pass 7's frames with his mouth more than one head radius from her ear):

| Shot | Camera | Words frames | Depth over 10 cm | Inside her outline (13 cm) | Kiss test | At her ear | Not at her ear |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7 | pass6 | 39 | 2016, 2028-2054 | 2032-2045 | none | 34 | - |
| S4.7 | pass7 | 39 | none | none | none | 17 | 2016, 2031-2051 |
| S4.7b | pass6 | 42 | 2197-2213 | 2197-2201 | 2237-2238 | 21 | - |
| S4.7b | pass7 | 42 | none | none | none | 22 | 2197-2212, 2220-2223 |
| S6.9 | pass6 | 41 | 3943-3947, 3953-3973 | 3955-3966 | none | 32 | - |
| S6.9 | pass7 | 41 | none | none | none | 25 | 3947-3948, 3958-3971 |
| S7.2 | pass6 | 38 | 4091-4100, 4114-4128 | 4115-4125 | none | 20 | - |
| S7.2 | pass7 | 38 | none | none | none | 18 | 4091-4104, 4119-4124 |
| S11.8 | pass6 | 39 | 7038-7045, 7050-7073 | 7039-7042, 7052-7063 | none | 32 | - |
| S11.8 | pass7 | 39 | none | none | none | 23 | 7043-7046, 7053-7064 |

## The checks of the changed shots

| Shot | Cam | 1 Follow | 2 Dark in view | 3 Behind at keys | 4 Q19 (<40 px at 1280) | 5 Crew | 6 Cut | 7 Needs | Landmarks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7 | close 39mm static | ok face 100% | ok 100% [follow4] | ok | follow4 47/71 | ok 2.8 m (lead1) | off @101.0 (WHIP 99: beat 2.00 in) | ear FAIL; partner ok | camcorder out |
| S4.7a | wide 28mm static | ok figure 90% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5] | ok; small (<20 px): 23 | **follow0 6/9**; **lead5 7/10**; **lead4 8/11**; **follow5 8/12**; **follow4 9/13**; **follow2 12/18**; **lead1 12/18**; **follow1 16/24**; crowd 55 of 55 under 40 (camera-real) | ok 4.8 m (follow_W00b) | one @104.0 (the phrase's 1) | class_push ok | camcorder in |
| S4.7b | close 70mm static | ok face 80% | ok 100% [lead1] | ok | lead1 52/78 | ok 4.6 m (lead_E06a) | off @110.0 (WHIP 107: beat 3.00 in) | ear FAIL | — |
| S5.2 | medium 35mm pan | ok figure 100% | ok 100% [1 crowd] | ok | no class; crowd 1 of 1 under 40 | ok 3.7 m (stranger) | off @124.0 (SP 121: beat 3.00 in) | note eye | door_sign in, door in |
| S5.3 | insert 76mm static | ok part 100% | exempt | ok | no class; crowd 0 of 1 under 40 | ok 2.5 m (doorman) | one @127.0 (walk_off 127: its 1) | note eye | coat_rack in, coat in |
| S5.4 | insert 50mm static | ok part 100% | exempt | FAIL rackside@first (151 deg, 50 px) | no class; crowd 0 of 1 under 40 | ok 2.8 m (stranger) | off @129.0 (walk_off 127: beat 2.00 in) | note eye | coat_rack in, coat in |
| S5.5 | insert 75mm static | ok part 100% | exempt | ok | no class | ok 2.1 m (doorman) | off @131.0 (walk_off 127: beat 4.00 in) | note eye | door in |
| S5.6 | close 68mm static | ok face 100% | ok 100% [2 crowd] | ok | no class; crowd 0 of 2 under 40 | ok 2.2 m (doorman) | off @135.0 (walk_off 127: beat 8.00 in) | note eye | dj_booth out, door in |
| S5.7 | medium 28mm pan | ok figure 84% | ok 100% [follow0, follow1, follow2, follow4, lead1, lead4, lead5 + 2 crowd] | ok; small (<20 px): 7 | **follow0 6/9**; **lead5 7/10**; **lead4 7/11**; **follow4 7/11**; **follow5 8/11**; **lead1 9/14**; **follow1 10/14**; **follow2 10/14**; crowd 6 of 6 under 40 | ok 2.3 m (doorman) | off @140.0 (walk_off 127: beat 13.00 in) | note eye | — |
| S6.9 | close 71mm static | FAIL face 52% | ok 100% [lead1] | FAIL lead1@first (131 deg, 111 px) | lead1 111/167 | ok 2.9 m (follow3) | off @197.0 (WHIP 195: beat 2.00 in) | ear FAIL; partner ok | backroom_door out, tapes out |
| S7.2 | close 81mm static | FAIL face 58% | ok 100% [follow2, lead1] | FAIL follow2@first (122 deg, 73 px); lead1@first (149 deg, 113 px); follow2@last (117 deg, 73 px) | follow2 73/110; lead1 113/170 | ok 2.7 m (follow4) | off @204.0 (WHIP 203: beat 1.00 in) | ear ok | — |
| S11.8 | close 95mm static | FAIL face 61% | exempt | ok | no class | ok 2.6 m (clone_lead_E04a) | off @349.0 (WHIP 348: beat 1.00 in) | ear ok | — |
| S12.1 | medium 39mm track (repair: otherside_az-10) | FAIL face 68% | exempt | ok | no class | ok 2.0 m (follow5) | one @352.0 (the phrase's 1) | note eye | — |
| S12.2 | medium 24mm static (repair: otherside_az-10) | ok figure 100% | exempt | ok | no class | ok 2.1 m (lead3) | anchor @356.0 | anchor ok | — |
| S12.2a | insert 97mm static (repair: az+10) | ok part 100% | exempt | ok | no class | ok 2.2 m (lead3) | anchor @361.0 | hands_joined ok | — |
| S12.3 | medium 45mm static | ok figure 100% | exempt | ok | no class | ok 2.0 m (clone_lead_W04b) | one @365.0 (freeze 365: its 1) | frozen eye; note eye | hall_window in, apartment_window in |

## Per-frame values, the cameras kept (pass 7's)


### S4.7

| Frame | Beat | Depth from her head middle, cm (max 10) | Outline, in 13 cm radii (more than 1) | Mouth to ear, head radii | Mouth to her mouth | His face angle from the lens |
| --- | --- | --- | --- | --- | --- | --- |
| 2016 | 100.99 | -5.9 | 1.56 | 1.07 | 2.07 | 100.5 |
| 2017 | 101.04 | -6.2 | 1.48 | 0.99 | 2.01 | 101.6 |
| 2018 | 101.09 | -6.5 | 1.43 | 0.92 | 1.95 | 103.4 |
| 2019 | 101.14 | -6.4 | 1.41 | 0.87 | 1.88 | 106.5 |
| 2020 | 101.19 | -6.4 | 1.43 | 0.86 | 1.84 | 109.8 |
| 2021 | 101.24 | -6.9 | 1.49 | 0.9 | 1.86 | 112.0 |
| 2022 | 101.29 | -7.4 | 1.53 | 0.95 | 1.93 | 113.7 |
| 2023 | 101.34 | -7.8 | 1.57 | 0.99 | 2.0 | 115.1 |
| 2024 | 101.39 | -7.8 | 1.58 | 1.0 | 2.04 | 116.4 |
| 2025 | 101.44 | -7.5 | 1.57 | 0.98 | 2.07 | 117.5 |
| 2026 | 101.49 | -7.0 | 1.55 | 0.96 | 2.09 | 118.4 |
| 2027 | 101.54 | -6.3 | 1.54 | 0.95 | 2.13 | 119.0 |
| 2028 | 101.59 | -5.7 | 1.53 | 0.95 | 2.17 | 119.2 |
| 2029 | 101.64 | -5.1 | 1.53 | 0.95 | 2.2 | 119.3 |
| 2030 | 101.69 | -4.6 | 1.55 | 0.98 | 2.25 | 119.2 |
| 2031 | 101.74 | -3.9 | 1.6 | 1.02 | 2.31 | 118.8 |
| 2032 | 101.79 | -3.1 | 1.66 | 1.09 | 2.4 | 118.2 |
| 2033 | 101.84 | -2.1 | 1.72 | 1.16 | 2.48 | 117.3 |
| 2034 | 101.89 | -1.1 | 1.76 | 1.19 | 2.52 | 116.2 |
| 2035 | 101.94 | -0.1 | 1.78 | 1.21 | 2.54 | 115.1 |
| 2036 | 101.99 | 0.8 | 1.79 | 1.21 | 2.54 | 113.8 |
| 2037 | 102.04 | 1.6 | 1.79 | 1.21 | 2.54 | 112.5 |
| 2038 | 102.09 | 2.2 | 1.8 | 1.22 | 2.55 | 111.3 |
| 2039 | 102.14 | 3.0 | 1.8 | 1.22 | 2.55 | 109.9 |
| 2040 | 102.19 | 3.8 | 1.81 | 1.24 | 2.57 | 108.4 |
| 2041 | 102.24 | 4.6 | 1.84 | 1.26 | 2.59 | 106.9 |
| 2042 | 102.29 | 5.5 | 1.86 | 1.29 | 2.62 | 105.3 |
| 2043 | 102.34 | 6.2 | 1.88 | 1.31 | 2.63 | 103.7 |
| 2044 | 102.39 | 6.8 | 1.87 | 1.3 | 2.62 | 102.3 |
| 2045 | 102.44 | 7.2 | 1.85 | 1.28 | 2.59 | 100.9 |
| 2046 | 102.49 | 7.5 | 1.81 | 1.23 | 2.55 | 99.5 |
| 2047 | 102.54 | 7.7 | 1.76 | 1.19 | 2.5 | 98.2 |
| 2048 | 102.59 | 7.9 | 1.71 | 1.14 | 2.45 | 96.9 |
| 2049 | 102.64 | 8.0 | 1.67 | 1.1 | 2.42 | 95.7 |
| 2050 | 102.69 | 8.1 | 1.63 | 1.07 | 2.38 | 94.5 |
| 2051 | 102.74 | 8.2 | 1.59 | 1.03 | 2.35 | 93.4 |
| 2052 | 102.79 | 8.3 | 1.56 | 1.0 | 2.33 | 92.4 |
| 2053 | 102.84 | 8.4 | 1.52 | 0.97 | 2.3 | 91.4 |
| 2054 | 102.89 | 8.5 | 1.5 | 0.95 | 2.29 | 90.4 |

### S4.7b

| Frame | Beat | Depth from her head middle, cm (max 10) | Outline, in 13 cm radii (more than 1) | Mouth to ear, head radii | Mouth to her mouth | His face angle from the lens |
| --- | --- | --- | --- | --- | --- | --- |
| 2197 | 110.01 | 0.7 | 1.79 | 1.21 | 2.3 | 74.1 |
| 2198 | 110.06 | -0.4 | 1.8 | 1.2 | 2.25 | 75.8 |
| 2199 | 110.11 | -1.3 | 1.81 | 1.21 | 2.23 | 77.5 |
| 2200 | 110.16 | -2.2 | 1.83 | 1.23 | 2.22 | 79.0 |
| 2201 | 110.21 | -3.3 | 1.86 | 1.26 | 2.23 | 80.4 |
| 2202 | 110.26 | -4.2 | 1.9 | 1.3 | 2.24 | 81.8 |
| 2203 | 110.31 | -5.0 | 1.92 | 1.33 | 2.24 | 83.3 |
| 2204 | 110.36 | -5.6 | 1.92 | 1.33 | 2.22 | 84.7 |
| 2205 | 110.41 | -5.9 | 1.9 | 1.3 | 2.18 | 86.1 |
| 2206 | 110.46 | -6.0 | 1.86 | 1.26 | 2.12 | 87.6 |
| 2207 | 110.51 | -6.1 | 1.81 | 1.21 | 2.07 | 89.0 |
| 2208 | 110.56 | -6.3 | 1.77 | 1.17 | 2.02 | 90.3 |
| 2209 | 110.61 | -6.5 | 1.73 | 1.13 | 1.98 | 91.6 |
| 2210 | 110.66 | -6.7 | 1.69 | 1.09 | 1.94 | 93.0 |
| 2211 | 110.71 | -6.9 | 1.66 | 1.06 | 1.9 | 94.2 |
| 2212 | 110.76 | -7.0 | 1.63 | 1.03 | 1.88 | 95.5 |
| 2213 | 110.81 | -7.1 | 1.59 | 1.0 | 1.85 | 96.6 |
| 2214 | 110.86 | -7.2 | 1.57 | 0.97 | 1.83 | 97.7 |
| 2215 | 110.91 | -7.4 | 1.55 | 0.96 | 1.83 | 98.8 |
| 2216 | 110.96 | -7.6 | 1.56 | 0.98 | 1.85 | 99.6 |
| 2217 | 111.01 | -8.3 | 1.57 | 0.99 | 1.87 | 100.7 |
| 2218 | 111.06 | -8.9 | 1.57 | 1.0 | 1.89 | 101.9 |
| 2219 | 111.11 | -9.4 | 1.56 | 1.0 | 1.92 | 103.4 |
| 2220 | 111.16 | -10.0 | 1.54 | 1.01 | 1.97 | 105.0 |
| 2221 | 111.21 | -9.5 | 1.6 | 1.1 | 2.09 | 106.1 |
| 2222 | 111.26 | -9.2 | 1.61 | 1.12 | 2.14 | 107.9 |
| 2223 | 111.31 | -8.6 | 1.55 | 1.06 | 2.09 | 111.1 |
| 2224 | 111.36 | -8.3 | 1.5 | 0.99 | 2.03 | 113.7 |
| 2225 | 111.41 | -8.3 | 1.48 | 0.94 | 1.99 | 115.5 |
| 2226 | 111.46 | -8.4 | 1.47 | 0.92 | 1.95 | 116.9 |
| 2227 | 111.51 | -8.2 | 1.44 | 0.88 | 1.92 | 118.3 |
| 2228 | 111.56 | -8.2 | 1.43 | 0.86 | 1.9 | 119.2 |
| 2229 | 111.61 | -8.2 | 1.42 | 0.84 | 1.88 | 120.0 |
| 2230 | 111.66 | -8.1 | 1.41 | 0.81 | 1.85 | 120.8 |
| 2231 | 111.71 | -7.9 | 1.38 | 0.78 | 1.82 | 121.5 |
| 2232 | 111.76 | -7.7 | 1.36 | 0.75 | 1.79 | 122.1 |
| 2233 | 111.81 | -7.6 | 1.34 | 0.73 | 1.77 | 122.7 |
| 2234 | 111.86 | -7.6 | 1.32 | 0.71 | 1.76 | 123.1 |
| 2235 | 111.91 | -7.7 | 1.32 | 0.7 | 1.75 | 123.6 |
| 2236 | 111.96 | -7.9 | 1.33 | 0.71 | 1.75 | 124.2 |
| 2237 | 112.00 | -8.0 | 1.36 | 0.74 | 1.78 | 124.6 |
| 2238 | 112.06 | -8.3 | 1.4 | 0.78 | 1.83 | 125.1 |

### S6.9

| Frame | Beat | Depth from her head middle, cm (max 10) | Outline, in 13 cm radii (more than 1) | Mouth to ear, head radii | Mouth to her mouth | His face angle from the lens |
| --- | --- | --- | --- | --- | --- | --- |
| 3943 | 197.00 | -2.1 | 1.34 | 0.85 | 2.28 | 130.9 |
| 3944 | 197.05 | -3.5 | 1.34 | 0.83 | 2.22 | 126.1 |
| 3945 | 197.10 | -4.6 | 1.43 | 0.86 | 2.19 | 119.6 |
| 3946 | 197.15 | -4.2 | 1.55 | 0.95 | 2.16 | 112.8 |
| 3947 | 197.20 | -2.4 | 1.63 | 1.02 | 2.16 | 108.3 |
| 3948 | 197.25 | 0.4 | 1.62 | 1.04 | 2.15 | 105.6 |
| 3949 | 197.30 | 3.5 | 1.54 | 1.0 | 2.13 | 103.6 |
| 3950 | 197.35 | 6.1 | 1.45 | 0.97 | 2.13 | 101.9 |
| 3951 | 197.40 | 8.1 | 1.35 | 0.93 | 2.15 | 100.4 |
| 3952 | 197.45 | 9.2 | 1.26 | 0.9 | 2.18 | 98.8 |
| 3953 | 197.50 | 9.7 | 1.21 | 0.9 | 2.22 | 96.4 |
| 3954 | 197.55 | 9.8 | 1.18 | 0.9 | 2.25 | 93.6 |
| 3955 | 197.60 | 9.7 | 1.19 | 0.92 | 2.29 | 90.7 |
| 3956 | 197.65 | 9.6 | 1.21 | 0.96 | 2.34 | 87.8 |
| 3957 | 197.70 | 9.7 | 1.26 | 1.0 | 2.4 | 85.2 |
| 3958 | 197.75 | 8.7 | 1.39 | 1.12 | 2.54 | 83.1 |
| 3959 | 197.80 | 7.3 | 1.52 | 1.24 | 2.66 | 81.0 |
| 3960 | 197.85 | 6.9 | 1.56 | 1.26 | 2.69 | 79.2 |
| 3961 | 197.90 | 6.2 | 1.6 | 1.27 | 2.69 | 77.6 |
| 3962 | 197.95 | 5.4 | 1.6 | 1.24 | 2.64 | 76.4 |
| 3963 | 198.00 | 4.5 | 1.58 | 1.18 | 2.57 | 75.5 |
| 3964 | 198.04 | 3.5 | 1.56 | 1.14 | 2.5 | 74.8 |
| 3965 | 198.09 | 2.6 | 1.56 | 1.12 | 2.46 | 74.2 |
| 3966 | 198.15 | 1.5 | 1.59 | 1.12 | 2.44 | 73.8 |
| 3967 | 198.19 | 0.5 | 1.61 | 1.13 | 2.42 | 73.4 |
| 3968 | 198.24 | -0.5 | 1.64 | 1.14 | 2.4 | 73.2 |
| 3969 | 198.29 | -1.3 | 1.65 | 1.13 | 2.35 | 73.1 |
| 3970 | 198.34 | -1.9 | 1.64 | 1.11 | 2.29 | 73.2 |
| 3971 | 198.39 | -2.3 | 1.6 | 1.05 | 2.19 | 73.6 |
| 3972 | 198.44 | -2.7 | 1.53 | 0.96 | 2.08 | 74.3 |
| 3973 | 198.49 | -3.1 | 1.44 | 0.87 | 1.96 | 75.0 |
| 3974 | 198.54 | -3.6 | 1.39 | 0.81 | 1.88 | 75.8 |
| 3975 | 198.59 | -4.2 | 1.35 | 0.77 | 1.81 | 76.6 |
| 3976 | 198.64 | -4.8 | 1.33 | 0.74 | 1.76 | 77.4 |
| 3977 | 198.69 | -5.5 | 1.32 | 0.72 | 1.72 | 78.2 |
| 3978 | 198.74 | -6.1 | 1.31 | 0.71 | 1.69 | 79.0 |
| 3979 | 198.79 | -6.6 | 1.31 | 0.71 | 1.67 | 79.8 |
| 3980 | 198.84 | -7.0 | 1.32 | 0.71 | 1.66 | 80.5 |
| 3981 | 198.89 | -7.2 | 1.34 | 0.73 | 1.66 | 81.2 |
| 3982 | 198.94 | -7.6 | 1.37 | 0.76 | 1.67 | 81.6 |
| 3983 | 198.99 | -8.1 | 1.42 | 0.8 | 1.69 | 81.5 |

### S7.2

| Frame | Beat | Depth from her head middle, cm (max 10) | Outline, in 13 cm radii (more than 1) | Mouth to ear, head radii | Mouth to her mouth | His face angle from the lens |
| --- | --- | --- | --- | --- | --- | --- |
| 4091 | 204.35 | 3.9 | 3.4 | 2.85 | 4.13 | 143.5 |
| 4092 | 204.40 | 5.4 | 3.29 | 2.75 | 4.03 | 141.4 |
| 4093 | 204.45 | 6.5 | 3.17 | 2.64 | 3.92 | 138.7 |
| 4094 | 204.50 | 7.3 | 3.04 | 2.5 | 3.79 | 135.6 |
| 4095 | 204.55 | 7.8 | 2.86 | 2.33 | 3.63 | 132.2 |
| 4096 | 204.60 | 8.4 | 2.68 | 2.15 | 3.45 | 128.7 |
| 4097 | 204.65 | 8.7 | 2.5 | 1.98 | 3.29 | 125.3 |
| 4098 | 204.70 | 9.0 | 2.35 | 1.84 | 3.15 | 121.9 |
| 4099 | 204.75 | 9.3 | 2.21 | 1.71 | 3.02 | 118.8 |
| 4100 | 204.80 | 9.6 | 2.06 | 1.57 | 2.89 | 116.0 |
| 4101 | 204.84 | 9.8 | 1.9 | 1.43 | 2.76 | 113.6 |
| 4102 | 204.90 | 9.8 | 1.74 | 1.3 | 2.64 | 111.5 |
| 4103 | 204.94 | 9.6 | 1.57 | 1.17 | 2.52 | 109.6 |
| 4104 | 204.99 | 8.3 | 1.42 | 1.04 | 2.38 | 107.6 |
| 4105 | 205.04 | 6.9 | 1.33 | 0.95 | 2.29 | 105.2 |
| 4106 | 205.09 | 6.1 | 1.27 | 0.88 | 2.2 | 102.5 |
| 4107 | 205.14 | 5.5 | 1.26 | 0.81 | 2.08 | 98.0 |
| 4108 | 205.19 | 5.6 | 1.31 | 0.82 | 2.01 | 93.1 |
| 4109 | 205.24 | 6.8 | 1.35 | 0.87 | 1.99 | 89.4 |
| 4110 | 205.29 | 8.3 | 1.33 | 0.88 | 2.0 | 87.1 |
| 4111 | 205.34 | 9.4 | 1.28 | 0.86 | 2.04 | 85.9 |
| 4112 | 205.39 | 9.8 | 1.23 | 0.84 | 2.1 | 85.1 |
| 4113 | 205.44 | 9.2 | 1.19 | 0.83 | 2.18 | 84.1 |
| 4114 | 205.49 | 8.4 | 1.2 | 0.86 | 2.25 | 82.6 |
| 4115 | 205.54 | 7.7 | 1.23 | 0.89 | 2.31 | 80.9 |
| 4116 | 205.59 | 7.0 | 1.27 | 0.92 | 2.34 | 79.3 |
| 4117 | 205.64 | 6.2 | 1.32 | 0.96 | 2.37 | 77.9 |
| 4118 | 205.69 | 5.4 | 1.39 | 1.0 | 2.41 | 76.9 |
| 4119 | 205.74 | 4.3 | 1.48 | 1.06 | 2.45 | 76.3 |
| 4120 | 205.79 | 2.9 | 1.56 | 1.12 | 2.47 | 76.0 |
| 4121 | 205.84 | 1.3 | 1.62 | 1.15 | 2.46 | 75.9 |
| 4122 | 205.89 | -0.2 | 1.63 | 1.13 | 2.39 | 76.1 |
| 4123 | 205.94 | -1.5 | 1.61 | 1.08 | 2.29 | 76.5 |
| 4124 | 205.99 | -2.7 | 1.58 | 1.03 | 2.18 | 77.1 |
| 4125 | 206.04 | -4.0 | 1.55 | 0.98 | 2.08 | 77.9 |
| 4126 | 206.09 | -5.4 | 1.53 | 0.94 | 1.98 | 78.8 |
| 4127 | 206.13 | -6.5 | 1.51 | 0.92 | 1.91 | 79.7 |
| 4128 | 206.19 | -7.8 | 1.49 | 0.9 | 1.83 | 80.7 |

### S11.8

| Frame | Beat | Depth from her head middle, cm (max 10) | Outline, in 13 cm radii (more than 1) | Mouth to ear, head radii | Mouth to her mouth | His face angle from the lens |
| --- | --- | --- | --- | --- | --- | --- |
| 7038 | 350.00 | 1.2 | 1.37 | 0.9 | 2.28 | 126.2 |
| 7039 | 350.05 | -0.0 | 1.32 | 0.83 | 2.19 | 122.9 |
| 7040 | 350.10 | -1.2 | 1.34 | 0.81 | 2.14 | 118.2 |
| 7041 | 350.15 | -2.0 | 1.42 | 0.85 | 2.09 | 111.4 |
| 7042 | 350.20 | -1.8 | 1.59 | 0.99 | 2.1 | 104.6 |
| 7043 | 350.25 | -0.0 | 1.72 | 1.12 | 2.12 | 99.1 |
| 7044 | 350.30 | 2.7 | 1.74 | 1.18 | 2.1 | 95.2 |
| 7045 | 350.35 | 5.5 | 1.67 | 1.15 | 2.07 | 93.0 |
| 7046 | 350.40 | 7.7 | 1.53 | 1.05 | 2.03 | 91.8 |
| 7047 | 350.45 | 9.0 | 1.33 | 0.91 | 2.02 | 90.9 |
| 7048 | 350.50 | 9.4 | 1.17 | 0.83 | 2.08 | 89.5 |
| 7049 | 350.55 | 9.5 | 1.12 | 0.83 | 2.15 | 87.2 |
| 7050 | 350.60 | 9.5 | 1.13 | 0.86 | 2.22 | 84.7 |
| 7051 | 350.64 | 9.4 | 1.18 | 0.92 | 2.31 | 82.4 |
| 7052 | 350.69 | 9.1 | 1.26 | 0.99 | 2.4 | 80.1 |
| 7053 | 350.74 | 8.6 | 1.35 | 1.07 | 2.5 | 78.1 |
| 7054 | 350.79 | 7.7 | 1.44 | 1.13 | 2.55 | 76.3 |
| 7055 | 350.84 | 6.5 | 1.48 | 1.13 | 2.55 | 75.0 |
| 7056 | 350.89 | 5.3 | 1.49 | 1.11 | 2.51 | 73.9 |
| 7057 | 350.94 | 4.0 | 1.49 | 1.08 | 2.46 | 73.2 |
| 7058 | 350.99 | 2.7 | 1.5 | 1.05 | 2.4 | 72.6 |
| 7059 | 351.04 | 1.4 | 1.51 | 1.03 | 2.35 | 72.2 |
| 7060 | 351.09 | 0.1 | 1.54 | 1.04 | 2.31 | 71.9 |
| 7061 | 351.14 | -1.4 | 1.59 | 1.07 | 2.3 | 71.6 |
| 7062 | 351.19 | -2.8 | 1.63 | 1.09 | 2.28 | 71.6 |
| 7063 | 351.24 | -3.8 | 1.64 | 1.09 | 2.23 | 71.8 |
| 7064 | 351.29 | -4.4 | 1.62 | 1.06 | 2.16 | 72.2 |
| 7065 | 351.33 | -4.7 | 1.58 | 1.0 | 2.07 | 72.8 |
| 7066 | 351.38 | -4.9 | 1.5 | 0.92 | 1.95 | 73.7 |
| 7067 | 351.43 | -5.1 | 1.43 | 0.83 | 1.84 | 74.6 |
| 7068 | 351.48 | -5.4 | 1.37 | 0.77 | 1.76 | 75.6 |
| 7069 | 351.53 | -5.9 | 1.34 | 0.73 | 1.69 | 76.6 |
| 7070 | 351.58 | -6.4 | 1.31 | 0.7 | 1.64 | 77.6 |
| 7071 | 351.63 | -7.0 | 1.29 | 0.68 | 1.59 | 78.6 |
| 7072 | 351.68 | -7.5 | 1.28 | 0.66 | 1.55 | 79.5 |
| 7073 | 351.73 | -8.1 | 1.27 | 0.65 | 1.52 | 80.5 |
| 7074 | 351.78 | -8.6 | 1.26 | 0.64 | 1.5 | 81.5 |
| 7075 | 351.83 | -9.0 | 1.26 | 0.63 | 1.48 | 82.4 |
| 7076 | 351.88 | -9.5 | 1.26 | 0.63 | 1.46 | 83.3 |

## Open questions

- **C47.** S4.7 and S4.7b: they pass every test only as small top-down frames (60 px head radius). Is rule 2 waived for a
  tight whisper close, or does the rig's lean or the couple's turn change so a low profile exists?
- **C48.** S6.9, S7.2, S11.8 at 42-45°: do they read as a whisper in a render, or is a lower angle with up to 12 failing frames
  (depth) preferable to look at?
- **C49.** S11.8: are the two clone couples in front of hers (E02a and E03a) both fine to clear?
- **C50.** S4.7a: the balcony side, and a red light about 2 px wide. Keep it, or add the insert?
- **C51.** S5.3: the coat at 67% and the envelope in 5 of 7 frames, from 63° off its front. Enough?

## The machine

- Up to 7 Python workers and one Blender at a time (workbench stills and three ray-cast probes, `-t 4`); the rig's round 39
  ran on the CPU. No Eevee render or ComfyUI from me.
- Disk: 134G free. `renders/m5/cameras/`: 50M.
- The config's `_pass` text strings are stale (`pass` is 7).
- The scratch searches (S5.3's ray probe, S5.6/S5.7, S4.7a) are in my scratchpad, not the repository.
