# M5 whisper cameras: two candidates a shot (decisions 119; draft for the logs)

Agent draft, 2026-11-29. Nothing committed, nothing written to config/m5_cameras.json or renders/m5/cameras/; the plan's
whisper entries stay at pass 7's. Script: `scripts/m5/whisper_candidates.py` (`--search`, `--write`). Folders:
`scratch/m5_whisper_candidates/<shot>_<A|B>/` with `camera.npz` (the plan's format), `hidden.json` (`hidden`, `cleared`),
`info.json` and `still.png` (a mannequin still at the words' middle frame, not a render).

## The search

12,600 positions a shot (14 elevations 2-35°, 90 bearings, 10 distances) at her head radius 90, 110 or 135 px; a frame holds
both heads. Kept, at every words frame: no kiss (the old test), the crew's 2 m (in 3D above 3.5 m), and a dark-skinned
dancer in the background at any size (a view class of head or body, crowd or class but not the couple). The depth rule is
dropped. The outline is his mouth outside a 13 cm disc at her head's middle and depth. The fewest outline failures with no kiss,
by elevation: S4.7 10 at 0-12°, 9, 8 at 20-25°, 7 at 25-30°, 1 at 31-35°; S4.7b 6, 6, 5, 3, 0; S6.9 7, 6, 3, 0, 0; S7.2
6, 5, 4, 0, 0; S11.8 5, 5, 3, 0, 0. The candidate cameras were then ray-tested against the set: 20 of 20 sightlines (his mouth,
her ear, both heads, at five words frames) clear, and nothing of the set in front in the frame, for all ten.

A is near 25-29°; B is lower, or the best-looking compromise where a lower one reads worse (the notes say which).

| Candidate | Elevation | Camera | Outline failures (words frames) | Kiss frames | At her ear (1.1 head radii) | Her face seen | Crew | Dark: background / any | By eye, one mannequin still |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7_A | 29° | 97 mm at [3.343, -5.333, 3.919] (air) | 8 of 39 (frames 2035, 2036, 2037, 2038, 2039, 2040, 2041, 2042), least 0.81 radii | 0 | 39 of 39 | 77% | 2.48 m (follow_E03a) | 100% / 100% | he stands left and a little above, his nose toward the top of her head; her face is three-quarter; not side by side |
| S4.7_B | 35° | 97 mm at [2.733, -5.566, 4.363] (air) | 2 of 39 (frames 2039, 2040), least 0.99 radii | 0 | 39 of 39 | 82% | 2.8 m (lead_E03a) | 100% / 100% | as A, 35°, the gap wider; the two outline failures touch the disc (0.99) |
| S4.7b_A | 29° | 113 mm at [4.508, -4.901, 4.304] (air) | 4 of 42 (frames 2197, 2198, 2199, 2200), least 0.81 radii | 0 | 37 of 42 | 14% | 2.72 m (lead_E03b) | 100% / 100% | he stands behind and above her right, frontal; her face isn't readable |
| S4.7b_B | 35° | 97 mm at [3.771, -0.854, 4.36] (air) | 0 of 42, least 1.03 radii | 0 | 28 of 42 | 0% | 2.83 m (follow_E06a) | 100% / 100% | side by side, both in profile, his nose toward her ear with a gap; her face isn't readable and his mouth is hidden in some frames (62% of words frames see it) |
| S6.9_A | 29° | 99 mm at [2.941, -6.128, 3.205] (air) | 0 of 41, least 1.04 radii | 0 | 36 of 41 | 61% | 2.53 m (follow3) | 100% / 100% | he leans over from behind, his nose down beside her cheek; her face three-quarter |
| S6.9_B | 17° | 82 mm at [3.771, -3.033, 2.785] (floor) | 6 of 41 (frames 3951, 3952, 3953, 3954, 3955, 3956), least 0.75 radii | 0 | 35 of 41 | 37% | 3.42 m (lead2) | 100% / 100% | lower, he stands behind her shoulder, frontal, the least like a whisper |
| S7.2_A | 29° | 97 mm at [4.198, -6.347, 3.981] (air) | 0 of 38, least 1.02 radii | 0 | 21 of 38 | 97% | 4.71 m (follow3) | 0% / 100% | he is beside and a little behind her, his nose at her temple with a gap; her face readable |
| S7.2_B | 23° | 119 mm at [3.614, -1.892, 3.511] (air) | 4 of 38 (frames 4112, 4113, 4114, 4115), least 0.84 radii | 0 | 23 of 38 | 68% | 3.44 m (follow4) | 100% / 100% | he is above-left, his nose down near her cheek; her face three-quarter |
| S11.8_A | 29° | 146 mm at [4.122, -6.703, 3.982] (air) | 0 of 39, least 1.04 radii | 0 | 34 of 39 | 62% | 2.69 m (clone_lead_E03b) | 0% / 100% | he leans over from behind, as S6.9_A, with a gap |
| S11.8_B | 17° | 190 mm at [6.615, -0.871, 3.897] (air) | 5 of 39 (frames 7047, 7048, 7049, 7050, 7051), least 0.75 radii | 0 | 34 of 39 | 36% | 2.57 m (clone_follow_E06b) | 0% / 100% | lower, he stands behind her, frontal, the least like a whisper |

- **Outline** is in 13 cm radii, more than 1 to pass; "FAIL" in the tables. S4.7 has no clean camera: A (29°) fails in 8 frames and B (35°)
  in 2, 2039 and 2040 (0.99, a touch on the disc).
- **S7.2:** its dark-skinned lead (lead1) is in view in every words frame, but A's background has no other dark-skinned
  dancer (0%). B's (23°) does (100%) and it fails the outline in 4 frames. The rule is "in the background": this is the
  one shot where A meets it only by him. There is no solved crowd for verse 3 (no
  `renders/m5/crowd_solved/verse3`), so S7.2's background is the class alone.
- **S11.8** is a clone-floor shot, exempt from rule 2; its background counts 0%, lead1 is dark-skinned. The two clone
  couples E02a and E03a are in both lists of hidden.json.
- **S4.7, S4.7b, S6.9, S7.2:** nobody hidden or cleared for these cameras (raised above 3.5 m, or no crowd within 2 m of a
  floor camera).
- **Not tested:** a camera that moves, the rendered words frames, hair (the 13 cm disc stands in), the lead's face at
  render. By eye the mannequins' heads have no hair.

## Rig files searched on (the committed rig, renders/m3/dance/<span>/joints.npz)

The hash of each is taken at the search and again when this file was written; all equal the committed manifest's. The class
is round 35's bodies. S11.8 is solve D's export (`final`). Round 39 writes to `scratch/m3_dance/r39` and is not read.

| Shot | Class joints | sha256 | Since the search | Crowd joints and sha256 |
| --- | --- | --- | --- | --- |
| S4.7 | renders/m3/dance/chorus1_tail/joints.npz | 72d007463f4b36670dc0bdb98a8a25e84986ec66235b5dcd63763f2a68817f2d | unchanged since the search | renders/m5/crowd_solved/chorus1_tail/joints.npz 1c6af1c9e00431ea10777c143925dd2128ddfa9675ebbdeec5477a89893e73a5 |
| S4.7b | renders/m3/dance/chorus1_tail/joints.npz | 72d007463f4b36670dc0bdb98a8a25e84986ec66235b5dcd63763f2a68817f2d | unchanged since the search | renders/m5/crowd_solved/chorus1_tail/joints.npz 1c6af1c9e00431ea10777c143925dd2128ddfa9675ebbdeec5477a89893e73a5 |
| S6.9 | renders/m3/dance/chorus2/joints.npz | 0b5c7dfbfd410dcb405285ad998596ce7e2c715a5078e7b6c00be2d3d4f7a075 | unchanged since the search | renders/m5/crowd_solved/chorus2/joints.npz 68ee28c54ac4bc6063870b407686e722ec37e67840c8666e50165429f87a07cd |
| S7.2 | renders/m3/dance/verse3/joints.npz | 90f3fbc128bd36f60e05e3347e77a59ca11833ed9a316130b4d63dcb45b24654 | unchanged since the search | - |
| S11.8 | renders/m3/dance/final/joints.npz | 88155c6209165340dc4c470429980fc14e0b10a5b185a504ebd0b468b45808c5 | unchanged since the search | renders/m5/crowd_solved/final/joints.npz 8325eaa7c7b43f5e95d0d997e3ae469bab8fc60f8db0ddd147644439a5868212 |

## Questions

- **C52.** S7.2: A (29°, no outline failures, her face readable) has no dark-skinned dancer behind; B (23°) has one and fails
  the outline in 4 frames. Which rule holds?
- **C53.** S4.7's fewest outline failures are 2 (35°) and 8 (29°). Is B's touch on the disc (0.99) fine, or is its 35° too steep?
- **C54.** S4.7b's B is the only side-by-side profile, and his mouth is hidden in 38% of its words frames. Is that a whisper?

## Per-frame values (words frames; A and B)

### S4.7

| Frame | Beat | A outline | A kiss | A mouth to ear | B outline | B kiss | B mouth to ear |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2016 | 100.99 | 1.41 | - | 1.08 | 1.37 | - | 1.06 |
| 2017 | 101.04 | 1.36 | - | 1.02 | 1.32 | - | 0.99 |
| 2018 | 101.09 | 1.34 | - | 0.97 | 1.29 | - | 0.95 |
| 2019 | 101.14 | 1.31 | - | 0.91 | 1.27 | - | 0.88 |
| 2020 | 101.19 | 1.34 | - | 0.88 | 1.30 | - | 0.85 |
| 2021 | 101.24 | 1.44 | - | 0.93 | 1.39 | - | 0.90 |
| 2022 | 101.29 | 1.55 | - | 1.01 | 1.51 | - | 0.98 |
| 2023 | 101.34 | 1.64 | - | 1.06 | 1.61 | - | 1.05 |
| 2024 | 101.39 | 1.68 | - | 1.07 | 1.66 | - | 1.07 |
| 2025 | 101.44 | 1.65 | - | 1.03 | 1.66 | - | 1.04 |
| 2026 | 101.49 | 1.59 | - | 0.96 | 1.62 | - | 1.00 |
| 2027 | 101.54 | 1.51 | - | 0.89 | 1.57 | - | 0.94 |
| 2028 | 101.59 | 1.43 | - | 0.83 | 1.51 | - | 0.90 |
| 2029 | 101.64 | 1.36 | - | 0.78 | 1.46 | - | 0.86 |
| 2030 | 101.69 | 1.30 | - | 0.74 | 1.42 | - | 0.83 |
| 2031 | 101.74 | 1.24 | - | 0.71 | 1.38 | - | 0.82 |
| 2032 | 101.79 | 1.17 | - | 0.68 | 1.33 | - | 0.80 |
| 2033 | 101.84 | 1.09 | - | 0.65 | 1.28 | - | 0.79 |
| 2034 | 101.89 | 1.01 | - | 0.62 | 1.22 | - | 0.76 |
| 2035 | 101.94 | 0.93 FAIL | - | 0.59 | 1.15 | - | 0.72 |
| 2036 | 101.99 | 0.86 FAIL | - | 0.57 | 1.09 | - | 0.70 |
| 2037 | 102.04 | 0.83 FAIL | - | 0.58 | 1.04 | - | 0.69 |
| 2038 | 102.09 | 0.82 FAIL | - | 0.60 | 1.02 | - | 0.69 |
| 2039 | 102.14 | 0.81 FAIL | - | 0.62 | 0.99 FAIL | - | 0.70 |
| 2040 | 102.19 | 0.84 FAIL | - | 0.67 | 0.99 FAIL | - | 0.72 |
| 2041 | 102.24 | 0.88 FAIL | - | 0.72 | 1.00 | - | 0.76 |
| 2042 | 102.29 | 0.95 FAIL | - | 0.78 | 1.03 | - | 0.80 |
| 2043 | 102.34 | 1.01 | - | 0.84 | 1.07 | - | 0.84 |
| 2044 | 102.39 | 1.06 | - | 0.87 | 1.09 | - | 0.86 |
| 2045 | 102.44 | 1.09 | - | 0.89 | 1.10 | - | 0.87 |
| 2046 | 102.49 | 1.11 | - | 0.89 | 1.11 | - | 0.86 |
| 2047 | 102.54 | 1.12 | - | 0.88 | 1.10 | - | 0.85 |
| 2048 | 102.59 | 1.13 | - | 0.88 | 1.10 | - | 0.85 |
| 2049 | 102.64 | 1.14 | - | 0.88 | 1.11 | - | 0.84 |
| 2050 | 102.69 | 1.16 | - | 0.88 | 1.12 | - | 0.84 |
| 2051 | 102.74 | 1.17 | - | 0.88 | 1.12 | - | 0.84 |
| 2052 | 102.79 | 1.18 | - | 0.87 | 1.13 | - | 0.83 |
| 2053 | 102.84 | 1.20 | - | 0.87 | 1.14 | - | 0.83 |
| 2054 | 102.89 | 1.22 | - | 0.88 | 1.16 | - | 0.84 |

### S4.7b

| Frame | Beat | A outline | A kiss | A mouth to ear | B outline | B kiss | B mouth to ear |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2197 | 110.01 | 0.81 FAIL | - | 0.62 | 1.55 | - | 1.13 |
| 2198 | 110.06 | 0.84 FAIL | - | 0.67 | 1.62 | - | 1.16 |
| 2199 | 110.11 | 0.88 FAIL | - | 0.71 | 1.67 | - | 1.19 |
| 2200 | 110.16 | 0.94 FAIL | - | 0.77 | 1.74 | - | 1.23 |
| 2201 | 110.21 | 1.03 | - | 0.85 | 1.81 | - | 1.28 |
| 2202 | 110.26 | 1.13 | - | 0.93 | 1.89 | - | 1.34 |
| 2203 | 110.31 | 1.22 | - | 1.00 | 1.94 | - | 1.37 |
| 2204 | 110.36 | 1.28 | - | 1.04 | 1.96 | - | 1.38 |
| 2205 | 110.41 | 1.31 | - | 1.05 | 1.94 | - | 1.35 |
| 2206 | 110.46 | 1.32 | - | 1.04 | 1.91 | - | 1.31 |
| 2207 | 110.51 | 1.32 | - | 1.02 | 1.87 | - | 1.26 |
| 2208 | 110.56 | 1.33 | - | 1.01 | 1.83 | - | 1.22 |
| 2209 | 110.61 | 1.34 | - | 1.00 | 1.79 | - | 1.18 |
| 2210 | 110.66 | 1.35 | - | 1.00 | 1.76 | - | 1.14 |
| 2211 | 110.71 | 1.36 | - | 0.99 | 1.72 | - | 1.10 |
| 2212 | 110.76 | 1.37 | - | 0.98 | 1.69 | - | 1.06 |
| 2213 | 110.81 | 1.37 | - | 0.97 | 1.66 | - | 1.02 |
| 2214 | 110.86 | 1.38 | - | 0.97 | 1.63 | - | 0.99 |
| 2215 | 110.91 | 1.40 | - | 0.98 | 1.61 | - | 0.97 |
| 2216 | 110.96 | 1.45 | - | 1.01 | 1.61 | - | 0.97 |
| 2217 | 111.01 | 1.51 | - | 1.05 | 1.61 | - | 0.98 |
| 2218 | 111.06 | 1.57 | - | 1.10 | 1.60 | - | 0.96 |
| 2219 | 111.11 | 1.61 | - | 1.13 | 1.56 | - | 0.93 |
| 2220 | 111.16 | 1.67 | - | 1.17 | 1.50 | - | 0.88 |
| 2221 | 111.21 | 1.73 | - | 1.21 | 1.49 | - | 0.90 |
| 2222 | 111.26 | 1.74 | - | 1.21 | 1.46 | - | 0.88 |
| 2223 | 111.31 | 1.68 | - | 1.13 | 1.39 | - | 0.82 |
| 2224 | 111.36 | 1.62 | - | 1.06 | 1.34 | - | 0.76 |
| 2225 | 111.41 | 1.60 | - | 1.02 | 1.31 | - | 0.72 |
| 2226 | 111.46 | 1.60 | - | 1.00 | 1.30 | - | 0.70 |
| 2227 | 111.51 | 1.57 | - | 0.96 | 1.27 | - | 0.68 |
| 2228 | 111.56 | 1.56 | - | 0.95 | 1.26 | - | 0.66 |
| 2229 | 111.61 | 1.56 | - | 0.93 | 1.25 | - | 0.65 |
| 2230 | 111.66 | 1.54 | - | 0.90 | 1.22 | - | 0.63 |
| 2231 | 111.71 | 1.51 | - | 0.86 | 1.19 | - | 0.61 |
| 2232 | 111.76 | 1.48 | - | 0.83 | 1.16 | - | 0.59 |
| 2233 | 111.81 | 1.46 | - | 0.81 | 1.12 | - | 0.56 |
| 2234 | 111.86 | 1.44 | - | 0.79 | 1.09 | - | 0.54 |
| 2235 | 111.91 | 1.43 | - | 0.78 | 1.06 | - | 0.53 |
| 2236 | 111.96 | 1.44 | - | 0.79 | 1.04 | - | 0.53 |
| 2237 | 112.00 | 1.46 | - | 0.83 | 1.04 | - | 0.54 |
| 2238 | 112.06 | 1.48 | - | 0.86 | 1.03 | - | 0.54 |

### S6.9

| Frame | Beat | A outline | A kiss | A mouth to ear | B outline | B kiss | B mouth to ear |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3943 | 197.00 | 1.13 | - | 0.80 | 1.30 | - | 0.79 |
| 3944 | 197.05 | 1.08 | - | 0.73 | 1.35 | - | 0.83 |
| 3945 | 197.10 | 1.11 | - | 0.69 | 1.46 | - | 0.92 |
| 3946 | 197.15 | 1.23 | - | 0.73 | 1.56 | - | 1.01 |
| 3947 | 197.20 | 1.38 | - | 0.84 | 1.57 | - | 1.05 |
| 3948 | 197.25 | 1.50 | - | 0.93 | 1.46 | - | 0.99 |
| 3949 | 197.30 | 1.55 | - | 0.98 | 1.26 | - | 0.87 |
| 3950 | 197.35 | 1.54 | - | 0.99 | 1.05 | - | 0.76 |
| 3951 | 197.40 | 1.46 | - | 0.95 | 0.86 FAIL | - | 0.69 |
| 3952 | 197.45 | 1.34 | - | 0.88 | 0.75 FAIL | - | 0.69 |
| 3953 | 197.50 | 1.24 | - | 0.83 | 0.75 FAIL | - | 0.73 |
| 3954 | 197.55 | 1.15 | - | 0.80 | 0.79 FAIL | - | 0.78 |
| 3955 | 197.60 | 1.10 | - | 0.79 | 0.85 FAIL | - | 0.83 |
| 3956 | 197.65 | 1.07 | - | 0.81 | 0.93 FAIL | - | 0.89 |
| 3957 | 197.70 | 1.04 | - | 0.82 | 1.03 | - | 0.95 |
| 3958 | 197.75 | 1.10 | - | 0.94 | 1.23 | - | 1.09 |
| 3959 | 197.80 | 1.18 | - | 1.06 | 1.42 | - | 1.23 |
| 3960 | 197.85 | 1.16 | - | 1.07 | 1.51 | - | 1.26 |
| 3961 | 197.90 | 1.17 | - | 1.08 | 1.58 | - | 1.27 |
| 3962 | 197.95 | 1.17 | - | 1.07 | 1.60 | - | 1.24 |
| 3963 | 198.00 | 1.17 | - | 1.05 | 1.58 | - | 1.18 |
| 3964 | 198.04 | 1.18 | - | 1.05 | 1.57 | - | 1.13 |
| 3965 | 198.09 | 1.22 | - | 1.06 | 1.57 | - | 1.10 |
| 3966 | 198.15 | 1.27 | - | 1.10 | 1.59 | - | 1.09 |
| 3967 | 198.19 | 1.33 | - | 1.14 | 1.61 | - | 1.09 |
| 3968 | 198.24 | 1.39 | - | 1.17 | 1.62 | - | 1.07 |
| 3969 | 198.29 | 1.43 | - | 1.19 | 1.62 | - | 1.05 |
| 3970 | 198.34 | 1.45 | - | 1.18 | 1.60 | - | 1.01 |
| 3971 | 198.39 | 1.44 | - | 1.14 | 1.54 | - | 0.95 |
| 3972 | 198.44 | 1.40 | - | 1.07 | 1.46 | - | 0.86 |
| 3973 | 198.49 | 1.35 | - | 1.01 | 1.37 | - | 0.76 |
| 3974 | 198.54 | 1.32 | - | 0.97 | 1.30 | - | 0.69 |
| 3975 | 198.59 | 1.32 | - | 0.95 | 1.25 | - | 0.64 |
| 3976 | 198.64 | 1.33 | - | 0.94 | 1.22 | - | 0.60 |
| 3977 | 198.69 | 1.34 | - | 0.94 | 1.19 | - | 0.57 |
| 3978 | 198.74 | 1.36 | - | 0.95 | 1.17 | - | 0.55 |
| 3979 | 198.79 | 1.38 | - | 0.96 | 1.15 | - | 0.54 |
| 3980 | 198.84 | 1.40 | - | 0.97 | 1.14 | - | 0.53 |
| 3981 | 198.89 | 1.43 | - | 0.98 | 1.14 | - | 0.52 |
| 3982 | 198.94 | 1.47 | - | 1.01 | 1.15 | - | 0.52 |
| 3983 | 198.99 | 1.53 | - | 1.05 | 1.17 | - | 0.54 |

### S7.2

| Frame | Beat | A outline | A kiss | A mouth to ear | B outline | B kiss | B mouth to ear |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4091 | 204.35 | 2.52 | - | 2.21 | 3.38 | - | 2.83 |
| 4092 | 204.40 | 2.55 | - | 2.25 | 3.27 | - | 2.71 |
| 4093 | 204.45 | 2.53 | - | 2.24 | 3.14 | - | 2.58 |
| 4094 | 204.50 | 2.49 | - | 2.19 | 2.99 | - | 2.43 |
| 4095 | 204.55 | 2.40 | - | 2.11 | 2.81 | - | 2.25 |
| 4096 | 204.60 | 2.31 | - | 2.00 | 2.62 | - | 2.05 |
| 4097 | 204.65 | 2.22 | - | 1.91 | 2.44 | - | 1.87 |
| 4098 | 204.70 | 2.14 | - | 1.82 | 2.27 | - | 1.72 |
| 4099 | 204.75 | 2.07 | - | 1.74 | 2.12 | - | 1.57 |
| 4100 | 204.80 | 2.00 | - | 1.66 | 1.95 | - | 1.41 |
| 4101 | 204.84 | 1.91 | - | 1.56 | 1.77 | - | 1.25 |
| 4102 | 204.90 | 1.81 | - | 1.46 | 1.58 | - | 1.09 |
| 4103 | 204.94 | 1.69 | - | 1.33 | 1.40 | - | 0.95 |
| 4104 | 204.99 | 1.52 | - | 1.16 | 1.26 | - | 0.84 |
| 4105 | 205.04 | 1.38 | - | 1.02 | 1.18 | - | 0.79 |
| 4106 | 205.09 | 1.30 | - | 0.92 | 1.14 | - | 0.76 |
| 4107 | 205.14 | 1.25 | - | 0.81 | 1.15 | - | 0.73 |
| 4108 | 205.19 | 1.28 | - | 0.77 | 1.20 | - | 0.76 |
| 4109 | 205.24 | 1.38 | - | 0.83 | 1.22 | - | 0.80 |
| 4110 | 205.29 | 1.47 | - | 0.89 | 1.14 | - | 0.78 |
| 4111 | 205.34 | 1.48 | - | 0.91 | 1.00 | - | 0.73 |
| 4112 | 205.39 | 1.43 | - | 0.89 | 0.89 FAIL | - | 0.70 |
| 4113 | 205.44 | 1.30 | - | 0.82 | 0.84 FAIL | - | 0.71 |
| 4114 | 205.49 | 1.18 | - | 0.78 | 0.88 FAIL | - | 0.77 |
| 4115 | 205.54 | 1.11 | - | 0.77 | 0.96 FAIL | - | 0.83 |
| 4116 | 205.59 | 1.06 | - | 0.78 | 1.03 | - | 0.88 |
| 4117 | 205.64 | 1.03 | - | 0.79 | 1.12 | - | 0.93 |
| 4118 | 205.69 | 1.02 | - | 0.83 | 1.22 | - | 1.00 |
| 4119 | 205.74 | 1.03 | - | 0.88 | 1.35 | - | 1.08 |
| 4120 | 205.79 | 1.06 | - | 0.95 | 1.47 | - | 1.15 |
| 4121 | 205.84 | 1.10 | - | 1.01 | 1.57 | - | 1.19 |
| 4122 | 205.89 | 1.13 | - | 1.04 | 1.61 | - | 1.19 |
| 4123 | 205.94 | 1.15 | - | 1.05 | 1.61 | - | 1.14 |
| 4124 | 205.99 | 1.19 | - | 1.06 | 1.60 | - | 1.09 |
| 4125 | 206.04 | 1.23 | - | 1.08 | 1.58 | - | 1.05 |
| 4126 | 206.09 | 1.29 | - | 1.12 | 1.57 | - | 1.01 |
| 4127 | 206.13 | 1.34 | - | 1.14 | 1.56 | - | 0.98 |
| 4128 | 206.19 | 1.41 | - | 1.18 | 1.54 | - | 0.95 |

### S11.8

| Frame | Beat | A outline | A kiss | A mouth to ear | B outline | B kiss | B mouth to ear |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 7038 | 350.00 | 1.21 | - | 0.88 | 1.27 | - | 0.77 |
| 7039 | 350.05 | 1.11 | - | 0.77 | 1.25 | - | 0.75 |
| 7040 | 350.10 | 1.07 | - | 0.70 | 1.29 | - | 0.79 |
| 7041 | 350.15 | 1.10 | - | 0.65 | 1.40 | - | 0.87 |
| 7042 | 350.20 | 1.23 | - | 0.71 | 1.55 | - | 1.02 |
| 7043 | 350.25 | 1.43 | - | 0.86 | 1.63 | - | 1.12 |
| 7044 | 350.30 | 1.60 | - | 1.00 | 1.57 | - | 1.12 |
| 7045 | 350.35 | 1.68 | - | 1.08 | 1.40 | - | 1.02 |
| 7046 | 350.40 | 1.64 | - | 1.06 | 1.15 | - | 0.86 |
| 7047 | 350.45 | 1.49 | - | 0.95 | 0.89 FAIL | - | 0.72 |
| 7048 | 350.50 | 1.30 | - | 0.84 | 0.75 FAIL | - | 0.68 |
| 7049 | 350.55 | 1.18 | - | 0.79 | 0.76 FAIL | - | 0.72 |
| 7050 | 350.60 | 1.11 | - | 0.78 | 0.83 FAIL | - | 0.78 |
| 7051 | 350.64 | 1.07 | - | 0.79 | 0.95 FAIL | - | 0.87 |
| 7052 | 350.69 | 1.05 | - | 0.83 | 1.09 | - | 0.96 |
| 7053 | 350.74 | 1.04 | - | 0.88 | 1.25 | - | 1.06 |
| 7054 | 350.79 | 1.04 | - | 0.92 | 1.38 | - | 1.13 |
| 7055 | 350.84 | 1.04 | - | 0.94 | 1.45 | - | 1.14 |
| 7056 | 350.89 | 1.05 | - | 0.95 | 1.48 | - | 1.11 |
| 7057 | 350.94 | 1.07 | - | 0.96 | 1.50 | - | 1.08 |
| 7058 | 350.99 | 1.11 | - | 0.98 | 1.50 | - | 1.05 |
| 7059 | 351.04 | 1.16 | - | 1.01 | 1.51 | - | 1.02 |
| 7060 | 351.09 | 1.22 | - | 1.06 | 1.53 | - | 1.02 |
| 7061 | 351.14 | 1.32 | - | 1.13 | 1.57 | - | 1.02 |
| 7062 | 351.19 | 1.41 | - | 1.19 | 1.59 | - | 1.02 |
| 7063 | 351.24 | 1.46 | - | 1.21 | 1.58 | - | 1.00 |
| 7064 | 351.29 | 1.48 | - | 1.21 | 1.56 | - | 0.96 |
| 7065 | 351.33 | 1.47 | - | 1.17 | 1.51 | - | 0.90 |
| 7066 | 351.38 | 1.42 | - | 1.10 | 1.43 | - | 0.81 |
| 7067 | 351.43 | 1.37 | - | 1.03 | 1.34 | - | 0.73 |
| 7068 | 351.48 | 1.34 | - | 0.99 | 1.28 | - | 0.66 |
| 7069 | 351.53 | 1.34 | - | 0.97 | 1.24 | - | 0.62 |
| 7070 | 351.58 | 1.34 | - | 0.96 | 1.20 | - | 0.58 |
| 7071 | 351.63 | 1.35 | - | 0.96 | 1.17 | - | 0.55 |
| 7072 | 351.68 | 1.37 | - | 0.96 | 1.15 | - | 0.53 |
| 7073 | 351.73 | 1.39 | - | 0.97 | 1.12 | - | 0.51 |
| 7074 | 351.78 | 1.40 | - | 0.98 | 1.10 | - | 0.49 |
| 7075 | 351.83 | 1.42 | - | 0.99 | 1.09 | - | 0.48 |
| 7076 | 351.88 | 1.44 | - | 1.00 | 1.07 | - | 0.47 |

