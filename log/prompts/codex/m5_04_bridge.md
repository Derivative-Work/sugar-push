# The bridge: sixteen seconds of animation, yours

You are working in this folder (`bridge/`). Its parent has its own Blender 5.2.6 (`../tools/blender-5.2.6-linux-x64/blender`, run it with `-b`; its Python has numpy), and the machine has `python3` with `cairo`, and `ffmpeg`. No network, no GPU. Change nothing outside `bridge/`.

## What this is
A music video for a breakup song the singer can't walk out of. It is set on a partner-dance floor in a faded ballroom, filmed photorealistically, and the picture melts more and more, like the output of an old video model, as the years go by to 2026. The bridge is the one clean place in it: the bass drops out, pizzicato strings, one voice. One person has left the floor and sits on a folding chair at its edge. The picture turns into a clean drawing: no melting, no glitches, no film grain. Then a photographed hand comes into the drawing and asks her back, and the melting dance floor returns with the next cut.

We made a version ourselves (`given/now_5782-6269.mp4`, source beside it). The director's word on it:

> I'm not a huge fan of the animation in the bridge. Let's see what Codex can pull off with it.

They didn't say more. Our own view of its faults: it looks like stock illustration (flat corporate vector people), the figure is a cut-out whose joints turn, she barely moves for seconds at a time, nothing has weight, the hands are mittens with lines, the face says nothing, the shots are the same drawing cropped six ways, and there is no idea in the drawing itself. **You are not asked to improve that version. Design and animate your own**, as an animation director with a strong hand would: a short film of sixteen seconds that people remember.

## The six shots, 30 frames a second, by song frame (first to last frame, both included)

| Shot | Frames | Sung (word: frame it starts on) | What must happen |
|---|---|---|---|
| S10.1 | 5782-5904 | "One (5786) sat (5801) out (5830) on (5850) a folding (5864) chair (5884)" | A clean folding chair at the edge of the dance floor; she sits down on it, landing on "sat". Her bag beside it. |
| S10.2 | 5905-5965 | "Shivering, (5903) sweating (5925) it out (5961)" | Her hands tremble slightly; it costs her something to sit still. |
| S10.3 | 5966-6046 | "Taking (5975) all (5991) her calls (6006) back home (6031)" | Her phone rings, she picks it up and answers, at her ear by "calls". The caption (below) is on screen for the whole shot. |
| S10.4 | 6047-6127 | "But (6047) her shoes, (6064) her shoes (6086) are still on (6111)" | Close on her laced dance shoes. She hasn't taken them off. |
| S10.5 | 6128-6208 | "Foot (6136) going (6148) one, (6172) two... (6188)" | Her foot taps on 6172 and again on 6188, all by itself; the figures "1" and "2" appear on those frames. |
| S10.6 | 6209-6269 | whispered: "They (6219) all (6232) come (6240) back. (6250)" | The photographed hand (`given/hand/`) reaches into the clean picture, palm up. She sees it, or feels it; her trembling stops. She doesn't take it. |

The beat (89 a minute) falls on 5782, 5802, 5823, 5843, 5864, 5884, 5905, 5925, 5945, 5966, 5986, 6006, 6026, 6047, 6067, 6087, 6108, 6128, 6148, 6168, 6189, 6209, 6229, 6250. Hard cuts between the shots on the frames above are expected in the edit; you may make some of the joins a move or a match instead, as long as each thing happens on its frames.

## What is fixed
- 1920 x 1080, square pixels, 30 fps, 488 frames.
- **It is a drawing, clean and exact.** No glitch, melt, noise, blur as an effect, or anything that looks like a fault. Within that the style is yours: line, shape, light, how much detail. It should feel made by hand and by one hand.
- **The dark palette:** the room is a very dark violet (`#1d1922`, floor `#29232f`), so that the cuts from and to the dark film are not a flash. The accent is a mint (`#8af3e1`, core `#f2fffc`): the lit line on the floor that marks the dancers' track, the "slot". It ends at her feet; she sits just outside its end. Mint is used for nothing but that line and the phone's light. See `given/before_5775.png` (the last shot before you) and `given/after_6285.png` (the first after).
- **She** is a grown woman and nobody in particular: not the woman in the film (who has very long dark hair and a denim shirt), and no resemblance to a real person. Modern plain clothes, laced dance shoes with a low heel. She has a face that acts, with little.
- **The caption** in S10.3, exactly: **Sitting out:** France's civil service, off US meeting apps by 2027 (the first two words semibold, on two lines). Font: `given/fonts/Jost-VF.ttf`, off-white `#fdf4e3`, cap height at least 26 px, fully readable from about 5976 to 6040, clear of her and of the frame's edge. The "1" and "2" in the same font, large. No other lettering, no logos.
- **The hand** in S10.6: `given/hand/<frame>.png`, 1920 x 1080 with transparency, already moving in from the left. Put it over your drawing unchanged in shape and colour and at full size (you may move the whole layer by a fixed offset, not scale or turn it). Compose the shot for it. Its soft edges were made against the dark violet of the wall, so keep what is directly behind it dark. The plain gold ring on it matters and has to be clearly visible in the open picture; don't point at it.
- Nothing in it reads as injury or self-harm. No children.
- Two quiet facts for the staging, never explained on screen: she answers her phone, which the woman in the film never does; and her foot still dances although she has left.

## What makes it good
- **Acting and weight.** Anticipation, follow-through, overlap; a body that settles into a chair with hips, back and shoulders arriving at different times; cloth and hair that lag; breath. Hands with real anatomy and gesture. A foot that taps from the ankle with the heel planted, and a leg that answers.
- **Something always lives**, and held poses are held on purpose.
- **Staging:** each shot its own composition, with depth, a clear outline and one thing to look at. A slow move of the camera is allowed where it means something.
- **An idea.** What does a clean drawing know that the film doesn't? Find something that only drawing can do and use it once or twice, simply. The story has to be understood without the words.
- It is watched on phones too: each shot's action must read at 426 x 240.
- No popping, sliding feet, jitter or swimming lines from frame to frame, unless a line that breathes is a choice of style, applied evenly and calmly.

## What to hand over, in `bridge/out/`
- `frames/<song frame>.png`, 5782 to 6269, complete, with caption, counts and hand.
- `bridge.mp4`: the frames at 30 fps, H.264, crf 14.
- `make/`: the scripts, and `run.sh`, which builds everything again and quits with an error code when something fails.
- `sheet.png`: a contact sheet, four frames per shot.
- `report.md`: the idea in a paragraph; what you did; how you checked it; what is still wrong. Be plain about faults.

## How to work
- Before animating, draw one key pose for each of the six shots, look at them together and critically, and redo what looks generic. Don't start on motion before the six stills would be worth framing.
- Then look at your own animation often: strips of consecutive frames, and small copies at 426 x 240. Check joints, hands and face at full size in every shot. Compare with how people really sit down, shiver, answer a phone and tap a foot.
- The computer is shared: at most 10 threads, at most 8 GB of memory, one Blender at a time. Give every long command a time limit.
- You have about two and a half hours. If time gets short, finish all six shots at a lower degree of detail rather than some of them well.
