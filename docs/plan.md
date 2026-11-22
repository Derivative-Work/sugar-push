# Production plan

Milestones for the brief (main tab rev 17, Cut list rev 2), with a human gate at the end of each. The audio's timing
is frozen (human interventions 4), so picture work runs on the draft while the human re-records the instructor; the
final master drops in at M8 without re-timing. Shot IDs (S1.1–S12.4) never change: inserts take a letter suffix,
removals retire their ID.

| # | Milestone | Agent does | Human gate | Needs the GPU |
| --- | --- | --- | --- | --- |
| M0 | Setup and import (done 2026-11-20) | Brief mirror (both tabs), planning chat and Suno captures, audio and stems, reference photos, people kit, logs, audio checks | Answer the open questions below | No |
| M1 | Audio check | WhisperX on the lead and backing stems: lyrics as sung against the brief, the four whispered partner lines (present? audible?), the instructor and phone placement, the [Break] silence, the Verse 2 xylophone return (brief S5.6); Microsoft's final outage report (due Nov 20) against the breakdown's "a day, a night" (F11); listening clips for the hook check | The hook check against ZABA (listen); whisper fixes if any; confirm the breakdown line | WhisperX (or CPU, slower) |
| M2 | Timing map (approved 2026-11-20) | Beat grid fitted to the swung groove (about 89–92 bpm), bars and counts with 1 and the anchor (5&6) marked, section boundaries, the year on screen per section; `config/shot_cues.json` conforming the 75-shot cut list to the 4:15 take (longer holds or lettered inserts where lines run past 4 counts); SRTs; review video with a click and the counts on screen | Approve the cues | No |
| M3 | Ballroom, dancers and overlays (built 2026-11-20, at the gate; production log 8–10; the dance rebuilt in a second pass after the human's notes, human interventions 9, decisions 12–13, production log 11, and its leads' signals moved earlier in a third round, human interventions 10, decisions 14, production log 12, and made readable from the follow's side in a fourth, human interventions 11, decisions 15, production log 13; a fifth slowed the hands and put the underarm pass under the arm, human interventions 12, decisions 16, production log 14; a sixth gave the pass room, decisions 17, production log 15, and a seventh took out her lunge, decisions 18, production log 16; an eighth put the underarm pass under the arm, human interventions 13, decisions 19, production log 17; a ninth cleared limbs out of bodies, human interventions 14, decisions 20, production log 18, and a tenth offset the whip's hold and took legs out of legs, decisions 21, production log 19; an eleventh stepped the whip's triple round the couple, decisions 22, production log 20; a twelfth took the hand jumps from 85 to 40 and found her raised elbow snapping, decisions 23, production log 21; a thirteenth made her elbow continuous and limb continuity a standing check, and found dancers' own legs passing through each other, decisions 24, production log 22) | Blender: the ballroom (decisions 3: arch, mezzanine frieze, draped windows, tables, bar, stair, string lights; faded and getting shabbier by year) and the undercurrent props (coat rack, camcorder, DJ booth and monitor, exit door and sign, wall clock, folding chair, the window across the street). Ever Present's people as the Follow, four or five leads, the instructor, the DJ and a crowd; a West Coast Swing rig on the grid (sugar push, side passes, anchor, the rotation line) with All Systems Operational's FK/IK and hand checks. Remotion: year counter, slot line, counts, lower thirds, pop-ups, REC dot, door sign, banners, the status-page callback, the opening card and the end card. Lighting board and overlay stills | Approve the hall, the dance and the overlays | Blender board renders |
| M4 | Look test | The Follow's reference image (FLUX.2 [dev], seeds from config); three routes on the same three shots (one 2015, one 2025, one 2026): Blender final look alone; Blender depth or pose guide into LTX-2.3 with the union-control IC-LoRA and the Follow's reference (decisions 4); plain LTX-2.3 image-to-video from generated stills. Then the artifact dial at four settings for the chosen route, 2015 to 2026 | Pick the route and the artifact arc | ComfyUI, Blender |
| M5 | Animatic | 540p animatic of every shot cut to the draft, overlays in place, artifacts at their planned level; agent review against the shot list's rules (one stable Follow, cuts on rotations and anchors, uncanny not injury, motifs never captioned) | Approve the cut | Blender, ComfyUI |
| M6 | Concept audit and facts | The five "Verify" rows of the fact card checked against primary sources; the audit prompt for the cross-lab audit (Copilot and ChatGPT included, as the brief asks), each maker's stake beside its findings | Run the audits in each lab's app; rule on rejected findings | No |
| M7 | Final picture | Generation section by section on the chosen route, props held steady across the artifacts (composited where the model won't keep them), 1080p cut, opening card, end card with "Derived from" credits and the disclosure; frame review for likeness, logos, injury-like artifacts and children | Review with sound | ComfyUI, Blender |
| M8 | Final audio and release | The human's re-recorded instructor and final master swapped in (timing checked against the draft), one post-filter pass at full strength (decisions 7; the M2b arc test was dropped), captions, description, thumbnail, release | Final approval | Short re-renders |

The fact-card checks (M6) and the outage report (M1) don't depend on any render, so they can run while M2–M5 proceed.

## Open questions from M0

Answers go in `log/human_interventions.md`.

1. **Picture route** (decisions 4): build the hall and the dance in Blender as guides for the video model, with the M4
   look test choosing between that, Blender alone and plain image-to-video? Or straight to generation?
2. **Post-filter on the final master:** was the draft mixed from Suno's stems or from the post-filtered take? And for
   the final, one full-strength pass (as for the raw take) or the brief's section arc (1.0 in 2015, down to 0 in the
   melt and final chorus, 1.0 in the bridge)? The brief planned the arc only for an ACE-Step take, but music-deslop
   takes `--strength` with `--source suno` too.
3. **Licences** (decisions 2): MIT code and CC BY-NC-SA 4.0 media, as in the rest of the series?
