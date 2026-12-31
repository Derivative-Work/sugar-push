# The bridge, third pass: draw over film

The director has seen your second version. Verbatim:

> While the animation quality is better, the drawings are still a little uncanny in ways that don't suit this, mostly around changing finger lengths and hand movements. There's one part where the wrist is bent beyond what should be possible on a person. It's AI melt, yes, but not the right kind and not at the right time.
>
> See about generating frames or video for it to animate against -- it seems to be good at the drawing part, just not the animation

So your drawing stays and your invented movement goes. **You now have film of an actress doing these actions, and you draw over it (rotoscoping).** Where your old pose and the film disagree, the film is right. `out_v2/` is a copy of your second version; go on working in `out/`.

## What went wrong
- S10.1, about 5868 to 5904: the far hand hangs from a wrist folded far past what a wrist can do, on an arm that comes out of her chest.
- S10.3, 5966 to 6012: the fingers are long while she reaches, short and fanned out when she lifts; the arm comes from below the picture and belongs to neither shoulder; at her ear the wrist is folded back on the forearm.
- S10.2: the lower hand's fingers are bent like hinges, once each, and slide as one piece.

## What you have: `given/film/`
The film is already cut to the song: `<shot>/<song frame>.jpg`, 1920 x 1080, one picture for each frame you draw. Its timing is right as it is; don't change it.

| Shot | What she does in the film |
|---|---|
| `S10.1/` | stands, folds, hands on her thighs, lands on the seat at 5801, breathes out, head up (5835 on), and from about 5876 her near hand slides up from the far hand to the far wrist and holds it |
| `S10.2/` | near hand on the far hand, both on her knee; the lower one trembles, the upper one presses and loosens |
| `S10.3/` | near hand closes on the phone (5974 to 5980), lifts it, turns it, to her near ear at 6006; the far hand goes down into her lap; she speaks around 6035 |
| `S10.6/` | lowered eyes; from about 6230 eyes first, then the head turns up |

- `<shot>/outlines.json`: smooth closed outlines of the hands, arms, face, hair, top, trousers, shoes, chair, phone, for every frame, found by a segmentation model. `hand0` and `hand1` are separate hands and can swap which one is nearer from shot to shot: look before you use them. Where hands lie on each other, trust the picture over the outline.
- `follow.py`: give it points on one frame (a knuckle, a nail, a crease) and it tells you where they are on every other frame of the shot, with a doubt value. Its head says how to run it. Good for a second or so at a time and useless across something that hides the point: mark again on later frames.
- `sugar_push.json`: the film's own dancers, recorded, for the lace dancers (below).

The film is only a guide for you and never seen in the video: don't paste, filter or posterise it. Its woman is nobody (generated), and she isn't your character: keep your character's face, hair, clothes, shoes and colours. Things in the film to ignore: the ring on her finger around 5980 (she wears **no ring**: a ring means something else in this video), the necklace, the heels, bare nails in the wide shot (yours are dark red everywhere), the smear at the left of S10.6.

## How
1. Lay the film under your drawing for each of the four shots. You may scale and shift the whole film for your composition (one scale and one shift for a shot, or one slow camera move), never turn, stretch or bend part of it.
2. **Hands and forearms are traced, frame by frame:** the outline, every finger that can be seen with its real joints, nails, the fingers that are hidden stay hidden. As many fingers as the film shows, as long as it shows them. A hand is drawn new for each pose; it isn't a shape that gets bent. If fingers blur in fast frames, take their lengths from the nearest sharp frames.
3. Arms, shoulders, head, back, hips, knees, feet: from the film too. The face acts as hers does, in your drawing.
4. Draw the way animators do: careful key drawings (say every third to sixth frame, closer where it is fast), and between them your lines travel with the followed points. Then smooth over time, so that no line swims or boils. If a hand looks better drawn on twos (one drawing for two frames), do that for the figure, while the camera still moves on every frame.
5. Your simplification is welcome: fewer lines, clear planes, your light. Simplify the same way on every frame.

## Shot by shot
- **S10.1:** the chair, bag, wall, lamps, mint line and light stay yours. Put the seat of your chair where the film's seat is under her.
- **S10.2:** the same two hands as at the end of S10.1. The tremble has to be felt, but it's the film's: small and fast. Leave the bead of sweat out, or let it run down once, clearly a drop.
- **S10.3:** the film cuts off the top of her hair and sits tight: use it at about four fifths of its size, lower in the picture, and draw the hair whole. The phone rings (its light, its buzz) until she lifts it. Caption as it is now, clear of her and of the phone.
- **S10.4, the lace dancers:** the director hasn't said a word about them; keep them, but let them do the real step. `sugar_push.json` is a recorded sugar push of the film's own couple, seen from the side, already on the song's frames: they come in, hands between them, closest at 6090, push off from each other's hands and travel apart. One bone, one length, always. Draw the lines out of the laces by about 6062 and keep the dance at its own speed. They needn't be wound up again: the shot may end at full stretch on 6127.
- **S10.5:** leave it exactly as it is.
- **S10.6:** the photographed hand, its place and its timing stay. Her face and hand from the film.

## Checks, before you hand over
- For each of the four shots, every fifth frame: your drawing at half strength over the film. Look at the hands at full size. Say in the report which frames you looked at and what you corrected.
- Measure the visible fingers' lengths and the forearms' in your drawing against the film's on the same frames. Report the worst ratio for each shot, and correct anything beyond 10 %.
- No wrist bends further than the film's.
- Strips of consecutive frames for flicker and swimming; then everything again at 426 x 240.
- As before: nothing on a hand that could read as a wound (no thin red strokes), no logos, no glitch, all 488 frames, cuts on their frames, caption and counts unchanged.

Hand over the same files in `out/` (`frames/`, `bridge.mp4`, `sheet.png`, `make/`, `report.md`), and `overlay.png`: the drawing over the film, four frames a shot. You have about two hours. The hands in S10.1 and S10.3 come first.
