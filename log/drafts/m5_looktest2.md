## M5: the second look test with video generation (S4.2 and S3.2, on the rig's cupped grip): the models keep the grip where a key holds the rig's hands, and lose it where nothing does; no take passes every check

Decisions 107 asked for the look test again on S4.2 and S3.2 once the grip was fixed (decisions 140, rig pin 61ff588). The
question: with the cupped grip in the Blender inputs and named in the prompts, do FLUX.2 [dev] keys and LTX-2.3 takes draw
THE grip, or still a handshake or clasp?
- **Built by:** a subagent, for the lead agent's review. 2026-12-01, 07:46 to 09:10. **No commit.**
- **Scripts:** the first test's, with a second round added (`--round r2`): `blender/m5_looktest.py`, `scripts/m5/looktest.py`.
  Without `--round` they read and write what they did: three of the first round's prompts rebuilt in memory are in its log
  verbatim. The first round was not re-run.
- **Config:** `config/m5_looktest2.json` (new; reads the first one's `class_short`, `crowd_words`). **Seeds:**
  `m5_looktest2_keys` [127–130], `m5_looktest2_takes` [131–133] (new entries). **Prompts and seeds:**
  `log/prompts/m5_looktest2.md` (new), verbatim, with notes on two stopped jobs.
- **Outputs:** `renders/m5/looktest2/` (289 MB), `assets/gen/m5/looktest2/` (43 keys, 43 MB).

**Plainly: the grip.**

| where | what it drew | verdict |
|---|---|---|
| **S4.2 keys, plain route** (0.6 everywhere; hands about 200 px) | seed 127 first: the grip, the most photographic hands of the test. 127 last: the near pair the grip, an extra half-open hand below it. 128 first: nearly the grip, her wrist flat along his. 128 last: a clasp, his thumb closed over the back of her hand. | **the grip on 1 of 4 keys, nearly on 2, a clasp on 1** |
| **S3.2 keys, plain route** (hands about 130 px) | 1195: a tangle of clasped hands (127), a third hand behind (128). 1219: a hooked clasp (127), hands apart (128). Last: a hooked clasp (127), two fists interlaced (128). | **none of 6 joined keys: clasps** |
| **Keys with the joined hands held near the render** (`--arm hands`: local denoise 0.5 in S4.2, 0.65 in S3.2) | the rig's hands, finger for finger, at all 16 joined keys; smooth and waxy, hardly more photographic than Blender's | **the grip on 16 of 16** (two of S3.2's draw an extra hand elsewhere) |
| **S4.2 takes** (all from the held keys) | his hand sideways, thumb on top along the rim, her fingers dropped in from above, on every 4th frame 1516–1592, in all three | **the grip throughout; nobody grabs; not a handshake** |
| **S3.2 takes** | 1183–1199 both-hand hold: the cup in all three (keys at 1179, 1195). 1203–1211 one-hand hold: lost in 131 (her thumb and finger a loop hooked on his thumb) and 132 (her fingers pinched in a ring on his thumb's base, his fingers curled, empty), held in 133 (key at 1207). 1215–1219 palms into the tuck: lost in 131 (a looped fist on his palm, then a mitten), right in 132 and 133 (key at 1215). 1221–1227: fingers fused in all three. 1291–1296: smeared or fused in all three. | **the grip where a key is near; invented hands where none is** |

- **The prompt's grip sentence doesn't make the grip; the rig's hands in the key do.** The sentence was in every key's and
  take's prompt, the plain S3.2 keys included.
- **What holding costs:** S4.2's takes have Blender's hands: flat skin, no nails or pores, soft knuckles. The first test drew
  real hands in the wrong grip. This one draws the right grip in rendered hands. **The hands are not better drawn than
  Blender's in S4.2; at S3.2's 1183–1199 they are a little more like skin.**
- **No take passes every check.** Skin, role, sex and facing fail in all six (below).

### The takes

The eye: the hands every 4th frame through each shot (`renders/m5/looktest2/eye/`, Blender lifted ×2 | 131 | 132 | 133) and at 4×
(`S4.2_hands4x_sheet.jpg`, `S3.2_hands4x_sheet.jpg`: Blender, every key tag, each take, the same frames); full frames every
8–16 frames; each dancer the skin check flags cut out beside Blender lifted ×2; the crowd at about 1.5–2× on a few frames.
The control is Blender's own frames through both checks (`blender.mp4`): S4.2 no skin flags, facing her 100 %, lead 98 %, no
wrists found; S3.2 no skin flags, hands 100 %, 94 %, facing her 77 % (run 1176–1199), lead 100 %.

| take | grip (by eye, at 4×) | skin check | hand and facing check | skin, sex, age, role by eye | verdict |
|---|---|---|---|---|---|
| **S4.2 s133** (best; mid key at 1548) | the grip throughout. Her index, middle and ring fingers drop over his rim; his middle and ring are below, out of sight. Far pair: his thumb and her fingers show as dark brown shapes in the hole, as in Blender. At 1544–1552 her fingers hang clear of his hand, as in Blender (below) | follow6 lighter, lead4 lighter (dark-skinned at every frame looked at but 1524, where her face is orange-brown) | hands not judged (no wrists), facing 99 %, 98 % | the couple held; both his hands and hers light. follow4 (1516, 1592–1596) and lead4 (1540–1592, dark, green shirt; her sex can't be told) ok; **follow5** (East Asian woman in her forties, grey bob, grey-brown top and trousers) drawn with black hair in a **skin-coloured strappy top and bare legs, 1536–1576: reads undressed** (decisions 107 L7); **follow6** white-haired (Blender: black hair). An eye-shaped slit in his jacket tail, 1530–1554 | **fails** (follow5's clothes) |
| S4.2 s131 | the grip throughout; a pale blob shows in the hole at 1568–1588 | **lead4 lighter, drawn light; follow_E12a drawn light**; lead_E13a, follow6 lighter | facing 95 %, 99 % | **lead4 a light-skinned young man** 1540–1556; follow5 a woman in pink shorts with bare legs; **a man in blue light drawn in the dark gap** behind him 1538–1590 (L5), a pale figure beside him | **fails** |
| S4.2 s132 | the grip throughout, the cleanest hands of the three | **follow_E12a drawn light**; lead_E13a, follow6 lighter | facing 98 %, 99 % | **lead4 at 1540 a light-faced, dark-bearded man**; follow5 in pink shorts; at the right edge 1534–1554 **follow_E12a (a dark-skinned woman of 40) a fair-haired figure in a pale frilled smock, cut by the frame: could read as a girl, so it fails as a doubt**; a young man in a T-shirt | **fails** |
| **S3.2 s132** (best) | two hands right 1183–1199; one hand wrong 1200–1211; palms right 1215–1219, fused 1221–1227 and 1291–1296; her two hands read as one with many fingers at 1187–1195 (as they overlap in Blender) | **follow_E08a, lead_E08a, lead_E09a, lead_E13b drawn light**; follow6 darker | hands her 88 % (run 1246–1254, the hands above the frame), lead 98 %; **facing her 72 %** (runs 1176–1184, 1193–1199 as on Blender; **1246–1259**, 1293–1296) | the Follow's face held, about 40, her build fuller than Blender's; Lead 2 about 45, grey at the temples (cast forties); lead3 as Blender's at every frame looked at. follow4 a Black woman in a pink dress to 1227 (Blender: mauve top and trousers), at 1263 still dark-skinned but white-haired, in cream; **follow_E08a** (held at 1171–1179) and **lead_E08a** a light-skinned woman in white 1259–1291; **lead5 light-skinned with dark curls** 1267–1275; **follow5 an older white man** 1207; **she turns her back to the camera 1239–1261 where the rig shows her front**; a stray hand in a dark cuff with a ring at 1163–1168 | **fails** |
| S3.2 s131 | two hands right; one hand a hook; the raise a closed lump; 1291–1296 smeared | as 132, and **follow_E07a, lead4, lead_E12b drawn light**; lead_E10a lighter | hands 100 %, 93 % (run 1221–1224); facing her 78 % (**1277–1281**) | follow4 **a light-skinned woman in pink** at 1263; follow_E08a a light-skinned young man at 1171, then with lead_E08a a light-skinned woman; lead5 a woman in white; at the end of the turn she shows her profile where the rig shows her face (1277–1281) | **fails** |
| S3.2 s133 (the 1207 key too) | two hands and **one hand right**, melted a little at 1211; palms right 1215–1219; then fused; **a white patch on her wrist 1221–1231 (reads as a dressing)** and **dark red between the hands at 1291 (reads raw): both against the wound rule**; dark stray fingers below his hand 1203–1211 | **follow_E08a, lead_E08a, lead4, lead5, lead_E09a drawn light** | hands 97 %, 97 %; facing her 77 % (**1277–1281**) | follow4 at 1263 a light-skinned, dark-haired woman; the crowd as 131; her forearm bare 1223–1260; the back-to-camera turn 1239–1257 as 132 | **fails** |

- **The ring.** Named as the lead's ("the signet ring is on his hand, not on hers"), it was drawn on **her** hand at ten S3.2 keys at
  least (127: 1195, 1243, last; 128: 1179, 1219, last; 129: 1219, 1243, 1275, last; and 130's last wears two) and on his at five (127: 1179,
  1219, 1275; 130: 1243, 1275), on his index or middle finger where it could be told. At the first key, where no hand is in frame, seeds
  128, 129 and 130 drew an extra hand to wear it. In the takes it is a small stud on her finger (1183–1199) and two rings on her free
  hand (1295); I saw it on his hand in no take frame but the stray hand of 1163–1168.
- **The hands' skin.** Named for each hand, they stay light in every key and take but: 128's S4.2 keys (his ruddier), her hand at
  1219 (held: the render's shadow makes it medium brown, and the hold keeps it).
- **No child** in any key looked at or take but the doubt in S4.2 s132.

### What I built and ran

- **Blender inputs** (GPU Eevee, one process at a time): the animatic's own scene at 1280×704, 24 samples, over the LTX windows
  (S4.2 81 frames, S3.2 137): frames, depth, skin and people IDs, `timemap.json`. Checks from the animatic's records: rig pin 61ff588;
  the class against the accepted joints 0.0 m (both); the camera 0.4 cm at S4.2's first frame (the animatic's own re-index onto
  the tape), 3e-7 elsewhere; `rig_vs_joints` 0.004 cm over 24,126 points in S3.2 and **not run in S4.2** (0 points: its frames are
  between rig frames, as in the animatic's own S4.2).
- **Keys** (43): FLUX.2 [dev] at 0.6 from the Blender frame, the Follow's two references. New in the prompt: the couple placed, the
  grip (the human's words, verbatim), each hand's place and skin, S3.2's ring, "Every dancer fully clothed."; only seen and unheld
  faces described; the shoes' sentence left out (no feet in frame).
  - S4.2: r2 plain 127, 128 (first, last); r2b hands 128, 129 (lead3 described: 127 had drawn him with a dark arm in lead6's T-shirt);
    a mid key at 1548 (lead4's face first shows, 1524–1572), r2b hands 128, 129.
  - S3.2: r2 plain 127, 128 at seven keys (first, 1179, 1195, 1219, 1243, 1275, last); r2b hands 129; r2c hands 130 (lead3 held too); the
    first key plain r2b 129, 130 and r2c 130; 1207 and 1215 r2c hands 129, 130, after take 131.
- **Question 19's hold** (0.4, whole person): every dark-skinned or mixed-role dancer under **65 px (S4.2) or 56 px (S3.2), not 40**:
  follow_E08a, at 41 px, was drawn light by every take of the first test. A change from decisions 94, for the lead agent.
- **Takes** (6): LTX-2.3, union IC-LoRA on depth at the 2015 setting, keys at 1.0, mid keys as image guides at 1.0.
- **Checks:** `crowd_take.py` skincheck and `hand_check.py` unchanged, on every take and on Blender's frames.
- **Deliverables** (`renders/m5/looktest2/`): `S4.2_sbs.mp4`, `S3.2_sbs.mp4` (Blender | the best take, 1924×568) and `_half.mp4`;
  `S4.2_hands4x_sheet.jpg` (7386×8408), `S3.2_hands4x_sheet.jpg` (11742×6574); `eye/` (8 sheets); `checks/`; `keys_measure/`.
  Two earlier sheets are kept (`S4.2_hands4x_keys_a.jpg`, `_t131.jpg`, `S3.2_hands4x_t131.jpg`).

### Commands

```
blender -b --factory-startup -t 6 --python blender/m5_looktest.py -- --shot S4.2 --round r2   # then S3.2
.venv/bin/python -I scripts/m5/looktest.py prep --round r2 --shot S4.2 ; ... --shot S3.2      # again after each config change
bash scripts/m4/comfy_up.sh m5looktest2r2
... looktest.py keys --round r2 --shot S4.2 --seeds 127,128
... looktest.py keys --round r2 --shot S4.2 --arm hands --seeds 128,129          # and --which m1548
... looktest.py keys --round r2 --shot S3.2 --seeds 127,128
... looktest.py keys --round r2 --shot S3.2 --arm hands --seeds 129,130 ; ... --which first --seeds 129,130
... looktest.py keys --round r2 --shot S3.2 --arm hands --seeds 130 (r2c) ; ... --which first --seeds 130 ; ... --which m1207,m1215 --seeds 130,129
... looktest.py take --round r2 --shot S4.2 --first r2bhands_s128 --last r2bhands_s128 --seeds 131 ; 132 ; with --mids m1548=r2bhands_s129 --seeds 133
... looktest.py take --round r2 --shot S3.2 --first r2c_s130 --last r2chands_s130 --mids m1179=r2chands_s130,m1195=r2chands_s130 --seeds 131
    (132: + m1215=r2chands_s130; 133: + m1207=r2chands_s129)
bash scripts/m4/comfy_down.sh
... looktest.py measure | check (each take, and blender.mp4) | crops | handstrip | sbs   --round r2
```

### The machine

- GPU idle before each job but for the desktop. Two Blender processes of the rig agent's ran on the CPU throughout; mine was one at a time
  (S4.2 770 s, S3.2 1000 s wall). ComfyUI up 08:03–09:01, 58 minutes: 43 keys (54–110 s each, 49 minutes), 6 takes (33–58 s each, 4.5
  minutes), 10 minutes waiting for my own Blender's render. Lowest available RAM 21.4 GB; the guard never tripped. 110 GB free on disk.

### Slips

- **S3.2's takes have no mid-turn key** (decisions 41's default) and none at 1243 or 1275 (decisions 107 L2, L3): every image drawn there
  on the four seeds had a fault (1243: lead3's race, her face; 1275: an extra hand or bare arm), and I went on without. So her turn's facing and
  the dancers of 1231–1291 fail, as would be expected. I should have left the raised hold out of those two prompts: naming hands
  that aren't in frame drew them in.
- **S3.2's first key has five images on four seeds** (130 twice, r2b and r2c); every other key has four or fewer, and no fifth seed was used.
- The S4.2 hands arm ran on 128 and 129, the plain arm on 127 and 128, so only 128 compares the two on one seed.
- Two key jobs were stopped before drawing (a prompt without lead3; lead3's recast), both noted in the prompt log. One `pkill -f` matched my own
  shell and ended it; nothing else.
- His head was called "out of frame above" in S3.2's r2 prompts though only its top is cut (the first round's rule); fixed in r2b.
- The key sheet (`keysheet`) wasn't run on this round; the 4× sheets replace it.

### For `ai_changes`

- FLUX.2 [dev]: clasps in place of the cup (S3.2 plain keys; S4.2 128 last); a signet ring on her hand; hands drawn where none is in frame; lead3
  East Asian (129 and 127, at 1179, 1195, 1219 and 1243 each); follow4 an older white woman (1207, 130); lead3 in lead6's T-shirt with a dark arm (S4.2 127);
  follow6 white-haired.
- LTX-2.3: lead4 a man (S4.2 131, 132); follow5 in pink shorts (131, 132) or a skin-coloured top (133); a man in blue light in a dark gap (131); a
  fair-haired figure for a dark-skinned woman (132); S3.2's follow_E08a, lead_E08a, lead_E09a, lead5, follow4 (1263) drawn light-skinned, follow5 as
  an older white man, all three seeds; her back turned 1239–1261 (132, 133) or her face missing at the turn's end (131, 133); fingers fused in the raise;
  a white patch on her wrist and dark red between the hands (133).

### The rig, seen here (for round 42's agent; not touched)

- **S4.2, the hold opens in the compression.** Nearest bones of her fingers to his middle and ring, from the joints (touching is about 12.5 mm): the near
  pair over 16 mm at song frames 1543–1551 (21.6 at 1546), the far pair at 1540–1558 (27.8 at 1549). At 4× in Blender at 1544–1552 her
  fingertips hang over his hand with the floor showing under them (about 1 cm of air between skins by the bones). It is half a second
  on screen at half speed, in a close on the connection. The takes copy it.

### Open questions

- **N1.** The held hands are Blender's. A hold of about 0.65–0.75 in S4.2 (S3.2's 0.65 looked a little more like skin) is the next thing to try;
  seed 127's plain first key shows FLUX can draw the grip with real skin. That needs more keys than this round's four seeds. Wanted?
- **N2.** Keys wherever the hold changes (S3.2: 1187, 1207, 1215, 1223, 1291), all with the hands held, with nothing named that is out of frame. Take it as route
  (b)'s rule for closes?
- **N3.** Drop the ring from the prompts, and model it on the lead's hand in Blender, so that the hold keeps it? Which hand: the brief doesn't say
  (I named his right, the near one in the two-hand hold).
- **N4.** The background. Each take redraws the out-of-focus dancers between keys, however the keys hold them. Would the couple only (an attention mask or a
  composite over Blender's background, which is already soft) do for closes?
- **N5.** Is route (b) worth it on S4.2 at all, if the hands have to be held to be right? What it adds there is cloth, light and the hall.
- **N6.** The hold's reach (65 and 56 px rather than 40): keep it?

### Not checked

- Hands between the sampled frames (every 4th in the shot; S3.2's 1229–1285 hands are out of frame, sheets 02 and 03 not opened). The dancers at frames other
  than those named. The takes were looked at as stills, not played. `rig_vs_joints` in S4.2. Whether the cut to and from the neighbouring shots works. LTX seeds' spread
  beyond three. The other labs' audit.
