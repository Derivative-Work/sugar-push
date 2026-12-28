# Real clothes and real hair for one dancing couple

You are working in this folder only. It has its own Blender 5.2.6 (`tools/blender-5.2.6-linux-x64/blender`, run it with `-b`), no network and no GPU. Render tests with Cycles on the CPU, small.

## What this is
A music video about a couple dancing West Coast Swing in a faded old ballroom. The picture is rendered in Blender and then passed through a video model that adds the look of real film. That model keeps the shapes it is given, so whatever looks like a game character in the render still looks like one at the end. The director's words about the current picture:

> The people are carrying some of look from the people kit forward, particularly in the unnatural smoothness of clothing, hair movement (or rather, the lack thereof), etc.

Your job is to fix that for the two main dancers in one shot. Somebody else is doing the same job separately from this same brief, and the director will see both.

## What you have
- `S2.2_couple.blend`: the two dancers with their recorded dance, the shot's own camera (keyed), its lights and a plain floor. Frames 476 to 621 at 30 fps. The shot itself is frames 521 to 619; what comes before is run-up for simulations.
  - She is `dance_follow3_fig17_rig`: body `Human.154`, shirt and jeans in one mesh `Human.male_casualsuit01.028`, hair shell `Human.long01.001`, trainers `Human.shoes06.019`.
  - He is `dance_lead3_fig18_rig`: body `Human.163`, suit with shirt and tie `Human.male_elegantsuit01.019`, hair shell `Human.afro01.019`, shoes `Human.shoes05.010`.
- `stills/`: three frames of the shot as rendered now, in the full room (frame numbers in the names).

## What to make
1. **Her clothes:** a worn cotton button shirt, dark blue, long sleeves, tucked into blue jeans with a dark belt. Real folds: at the elbows, under the arms, across the back, where the shirt is tucked in, at the knees and hips of the jeans, stacked at the ankles. They must move and settle as she dances.
2. **His clothes:** a plain dark wool suit with a white shirt and a dark tie. Weight, sleeve creases, a jacket that hangs and swings a little from the shoulders, trousers that break over the shoes.
3. **Her hair:** long, straight, dark brown, down to her waist, as real strands with some loose ones, swinging and settling with her movement.
4. **His hair:** short, dark, curly, as real strands or curls, with a natural hairline.
5. Anything else about the two of them that gives away the people kit and that you can improve without breaking the rules below.

## Rules
- Do not change the dance: bodies, heads, hands and feet stay exactly where the recorded dance puts them, on every frame. Hands and skin stay visible as they are now. Nothing may cover or cut into the joined hands.
- No clothing passing through a body or through the partner that the shot's camera can see. No popping, jitter or stretching.
- The same two people: the same builds, faces, colours of clothes and skin tones. Ordinary adults in ordinary clothes. No logos, no lettering, no real person's likeness. She wears flat shoes, never heels.
- Everything original or made from what is in the file.

## What to hand over, in `out/`
- `couple_codex.blend`: opens on its own with no add-on and no script, and plays frames 476 to 621. What you made is in a collection called `NEW`, its animation baked (Alembic files beside it, or baked into the file), with its materials. A text block called `REPLACES` in the file lists, one per line, the names of the original objects that yours take the place of.
- `make/`: the scripts that made it, so that it can be made again for other shots of the same two people.
- `stills/`: your test renders of frames 521, 560, 590 and 619 through the shot's camera, 1280 x 720.
- `report.md`: what you did, how long each step takes, what is still wrong. Be plain about faults.

## How to work
- Look at your own renders often and critically: compare with how a photograph of two people dancing in such clothes would look, not with the render you started from.
- Check frames across the whole shot, not only the four stills, and measure what you can (clothes against bodies, largest step between frames).
- You have up to about three hours. A finished, clean result for both dancers matters more than extra detail on one of them.
