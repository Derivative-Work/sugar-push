# S4.7 and S4.7b again (decisions 92, C25): draft for the logs

Agent draft, 2026-11-29, about 25 minutes inside the 40-minute box. Only S4.7 and S4.7b are touched; the plan's
cameras for them in `config/m5_cameras.json` are unchanged (decisions 92's exception) until the lead takes one of
these. Nothing is committed.

## What I ran

**`scripts/m5/camera_plan.py --whisper S4.7,S4.7b`** (a new search in my script; nothing else in the plan
changes). For each shot it tries a static camera:
- raised to 2.3, 2.45 or 2.6 m;
- every 5° round the couple, 3.5 to 11 m off;
- on a lens chosen so her head radius is about 110 px at 1280x704 (109-263 mm);
- inside the hall's walls (0.4 m off them);
- aimed between her face, the ear nearer his mouth, and his mouth.

**Scores over the shot's frames** (every 6th, plus the keys and the middle):
- **Her face share:** her head at least 60% clear and her face under 100° from the lens.
- **Mouth at her ear in frame:** his mouth (his nose 4.5 cm down) within one of her head radii of her ear, as a share
  of frames, and the median distance in head radii.
- **His eyes seen:** either eye in frame and not hidden behind her head.
- **Foreground crossings:** frames where another dancer's head is in frame and nearer the lens than hers by more than
  0.3 m.
- **Hard:** crew space, rule 2 (a dark-skinned dancer in view, crowd adults at 20 px or more, both keys and 90% of
  frames).
- **Class dancers** are cleared by M4's rule, as in every close. Crowd dancers stay, so their crossings count.

**Step 2:** the same at 1.5 m crew space with the nearest crowd couple cleared.

**Ranking:** no crossings first, then the mouth-at-ear share, then her face, then his eyes. The best camera per shot
gets the full check (`compute`) and every-frame numbers, plus workbench stills at the first, middle and last frames:
`review/m5_cameras4_whisper.jpg` (red ring her ear, yellow ring his mouth), and
`renders/m5/cameras/_whisper/S4.7{,b}_{first,mid,last}.png`.

**Data:** `renders/m5/cameras/_whisper/search.json` (top 30 of each search), `chosen.json` and `per_frame.json`.

Commands:
```
.venv/bin/python -I scripts/m5/camera_plan.py --whisper S4.7,S4.7b --procs 4      # 165 s, 4 searches of ~1,230 cameras
.venv/bin/python -I <scratch>/whisper_stills.py                                  # the full check, stills and sheet
```

## The searches

| Shot | Crew rule | Pass the hard rules | Best camera | Crew | Her face | Mouth at her ear | His eyes seen | Crossings | Rule 2 | Cleared |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7 | 2.0 m, nothing cleared | 123 of 1230 | 262.5 mm at [-2.88, -13.153, 2.3] | 2.06 m | 75% | 33% (median 1.78 r) | 100% | 0 | 100% | — |
| S4.7 | 1.5 m, nearest crowd couple cleared | 291 of 1230 | 262.5 mm at [-2.88, -13.153, 2.3] | 2.75 m | 75% | 33% (median 1.78 r) | 100% | 0 | 100% | follow_W00a, lead_W00a |
| S4.7b | 2.0 m, nothing cleared | 105 of 1224 | 215.1 mm at [8.348, -0.139, 2.3] | 2.24 m | 36% | 23% (median 2.16 r) | 100% | 0 | 100% | — |
| S4.7b | 1.5 m, nearest crowd couple cleared | 287 of 1224 | 215.9 mm at [8.112, 0.61, 2.6] | 2.32 m | 41% | 23% (median 2.64 r) | 100% | 0 | 100% | follow_E07b, lead_E07b |

- **Step 1 is enough for the hard rules.** Cameras that keep 2 m with nothing cleared exist for both shots, from far
  off on a long lens: S4.7 from the entrance end at 11 m, S4.7b from the +X perimeter at 9 m.
- **Step 2 finds the same best cameras.** Clearing the nearest couple buys crew space, not the composition.
- **Before the walls were added**, S4.7b's best stood outside the +X wall (x 10.6), and its stills were blank.

## The chosen cameras, checked in full, frame by frame

| Shot | Frames (first, mid, last) | Camera | Crew | Rule 2 | Her face (keys) | Mouth at her ear | Both, with her face | During the words | His eyes in frame | Class cleared |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S4.7 | 2016, 2045, 2080 | 262.5 mm at [-2.88, -13.153, 2.3] | 2.06 m (follow_W00a) | 100%, keys ok | 84% (keys head/behind/108px, head/behind/113px) | 22 of 60 | 13 ([103.09, 103.69]) | 0 of 39 | 60 of 60 | follow1, lead1 |
| S4.7b | 2197, 2256, 2317 | 215.1 mm at [8.348, -0.139, 2.3] | 2.24 m (follow_E06b) | 100%, keys ok | 43% (keys head/behind/118px, part/front/104px) | 20 of 120 | 4 ([112.21, 112.35]) | 0 of 42 | 120 of 120 | — |

The words are "Cancel anytime" at beats 100.97-102.9 (S4.7) and the whisper again at 109.9-112.1 (S4.7b).

- **The hard rules hold for both** (2 m, nothing cleared, rule 2), and no crowd head crosses the foreground.
- **The picture doesn't hold.**
  - The whip's closed turn rotates the couple through the shot, so one static angle has his mouth at her ear with her
    face reading for 13 frames (S4.7, beats 103.1-103.7) or 4 frames (S4.7b, 112.2-112.35). That is after the words,
    and never during them.
  - His eyes are in frame in every frame of both shots.
  - In S4.7b, Lead 2's own head covers her face for most of the turn.
  - In S4.7, her face is turned away at both keys, though it reads for 84% of the shot.
- **Why:** the rig's whisper keeps his nose 42-46 cm from her ear. At that spacing, his mouth lines up with her ear
  only when the camera looks along the line between them. That is her profile, and his face then sits beside hers,
  not behind it. Foreshortening from a raised camera can't hide 45 cm.

## Proposals

1. **The real fix is the rig:** his head leans in for the whisper beats (S4.7: 101-103; S4.7b: 110-112), to about
   15 cm from her ear, as round 31 built for S11.8's reel ("his face 16 cm from her right ear").
   - Decisions 82 left the lean to the animatic. With it, the 262 mm raised camera above should hold "lips at her
     ear, his face out of frame", because his face goes behind her head on her side.
   - The search re-runs unchanged on the new joints: `--whisper S4.7,S4.7b`.
2. **Until then, the exception stands** (decisions 92). If the animatic wants a better stand-in:
   - S4.7: the 262 mm raised camera from the entrance end (crew 2.06 m, nothing cleared, her face 84%, no foreground
     head), its whisper composition 13 frames after the words.
   - S4.7b: no camera found serves the picture. Its best is covered by Lead 2's head.

## Open questions

- **C28.** Ask the rig for the whisper lean at S4.7 (101-103) and S4.7b (110-112), the same build as S11.8's reel, so
  a static camera can hold the picture? Or keep the exception?
- **C29.** S4.7's raised 262 mm camera as the animatic's stand-in meanwhile, or the third pass's 169 mm statics?
- **C30.** The same lean question for S6.9 (Partner 3's whisper): its close follows her round and passes the hard
  rules, but "his face out of frame" fails there too (his eyes in frame). S7.2's ear check passes.
