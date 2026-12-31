# Notes on the third pass: one shot, S10.3

The third pass is in the film. S10.1, S10.2, S10.4, S10.5 and S10.6 stay exactly as they are, byte for byte. Only S10.3 (5966 to 6046) is drawn again.

## What the director says
"the hand holding the phone has its fingers curled really unnaturally"

They are right:
- **5984 to 5999:** the hand turns over inside three blurred frames of film, so you had to guess. The three lower fingers became a stack of zigzags with loops for knuckles.
- **6000 to 6046:** the index finger points alone, the other three fan out and stop as round stubs on the phone's edge, with slivers of nail. A relaxed hand doesn't hold a phone like that.

## New film
`given/film/S10.3/` is new (the old one is in `given/film_v3/S10.3/`). She holds the phone in front of her in both hands, as one reads it, and looks down at it; it buzzes. At 5988 the near hand lifts it, the far hand lets go and sinks into her lap (gone behind the arm by about 6000), and at 6004 the phone is at her ear and stays there. She never changes her grip. She looks ahead, and speaks if you want her to, around 6035. Same files as before: a picture for each song frame, `outlines.json`, `flow.npz`; `follow.py` works on it. Its timing is right as it is. Its framing is close to the old one's: use one scale and one shift again and put her where she is now, hair whole, clear of the caption.

## The hand: what it must look like
- **One grip for the whole shot,** the film's. Reading (to 5988): the phone is seen nearly edge-on, thumb on the near edge, the fingers lying close together behind it. On the way and at the ear: we see the back of the hand; three long fingers lie flat, close together and nearly parallel across the back of the phone, almost straight, each with its whole nail; the little finger lies along the front edge; the thumb is mostly hidden on the far edge by her neck.
- **Draw the fingers as one group first** (one mitten shape), then part it with three thin lines. Only narrow slits of dark phone between the fingers, as in the film.
- **Where a finger or the thumb goes over the phone's edge, it goes behind it:** the phone's edge line cuts it off cleanly. No round stub sitting on the edge, no sliver of nail there.
- Each finger has at most two soft bends in the same direction. Nothing hooks, zigzags or loops; no knuckle rings.
- **Where the film is wrong, a natural hand wins.** The film is generated and can be odd or blurred. If its hand on some frame is one that you couldn't comfortably make yourself with a phone, take the nearest good frame's hand and carry it along with the wrist and the phone.
- The hand, the phone and the forearm move together as one thing, so you may well draw two or three good key hands (reading, on the way, at the ear) and turn between them, rather than trace every frame. The wrist stays nearly straight.
- The other arm: only if the film shows it, and then with a hand at rest.

Everything else as before: her character, your drawing, the ring and buzz of the phone until she lifts it, no ring on her finger, caption unchanged to the pixel, 5966 a cut and 6047 a cut, nothing that reads as a wound, no melting.

## Checks
- Every third frame of the shot, the hand at full size, by itself: is it a hand you could make? Say in the report which frames you changed and why.
- Finger and forearm lengths constant through the shot, within 8 %, foreshortening aside.
- Consecutive frames for swimming lines. Then at 426 x 240.
- All other frames of `out/frames/` unchanged (compare hashes).

Hand over in `out/` as before (`frames/`, `bridge.mp4`, `sheet.png`, `overlay.png`, `make/`, `report.md`), and `phone.png`: the hand with the phone at full size, every sixth frame. You have about an hour.
