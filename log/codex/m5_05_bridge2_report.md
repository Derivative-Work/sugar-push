# Sitting out

The free end of each shoelace draws a partner. They step together on the light, put their hands against each other and lean back until the laces pull taut. For twenty frames each has the other’s weight. That’s the contact the photographed hand will never get. By the time her foot counts, all that’s left of the dance is the tapping.

## Second pass

I kept the six compositions, the light, the cut points and the timing of the performance. I drew the shapes with Cairo and animated the curves, poses and camera in Python.

- **The chair.** The knees now follow the hips with both ankles planted. I set a fixed length for each upper and lower arm and leg, then found the elbows and knees from those lengths on every frame. The far elbow stays bent and low. The forearm catches the same warm light as the near one, in shade. Her hand reaches for balance and settles on the knee. The seat takes her weight on 5801. After her breath she looks along the line, then down as she reaches for her wrist.
- **The hands.** Each hand has a continuous contour through the finger webs. The light runs over the knuckles into the fingers and the shadows turn brown and plum. The grip tightens and gives a little as her wrist shakes. The bead of sweat lands on 5925.
- **The call.** I joined the fingers, knuckles, wrist and forearm in one silhouette. Her thumb slips behind the screen. The phone reaches her ear by 6006. I lifted the hair off the far eyebrow in both close-ups.
- **The shoes.** A small ring of holes replaces the two chevrons. Each dancer is one continuous stroke from the bow, doubling back along the same path where it branches. They step in, meet on 6087, bend into the contact and push off. Their arms lengthen through 6100–6106. The gold tips part on 6107 and the lines wind back into the bows.
- **The counts and the invitation.** The taps and counts stay on 6172 and 6188. I kept the final look from palm to partner and the stop in the tremor, with a small change to the shadows on her fingers. The hand plates are at native size and colour, shifted down 138 pixels throughout.

## Rebuild

Run `./make/run.sh` from this directory with `given` beside `out`. It uses system Python with Pycairo and Pillow, FFmpeg and ffprobe. It draws the numbered PNGs on the CPU, checks the motion and frames, makes the sheet and encodes a silent H.264 picture master at CRF 14.

## Checks

I compared the shots with the first pass, inspected full-size crops of the joints, fingers, faces and shoes, and looked at consecutive frames through the sit, the wrist hold and the lace phrase. I checked the encoded picture at 426 × 240. This caught a knee crossing the skirt, a heel meeting the edge of the shoe and a hard end to the shadow at the phone elbow. I corrected all three.

I measured the eight limb segments on all 123 frames of the wide shot before the camera move. Each length stays constant. The rebuild also checks the two bow attachments and the exact frames of contact. The caption area matches the first pass throughout 5966–6046. The supplied Jost has a 37-pixel capital H at this size, with weights 600 and 410. All 81 tapping PNGs match the first pass byte for byte. I checked the 61 invitation PNGs against fresh composites and compared the area under the photographed hand with the first pass.

The movie has 488 frames at 1920 × 1080 with square pixels and 30 frames per second. I decoded it and compared every frame with its corresponding PNG.

## Limits

The phone passes in front of her face for a few frames on the way to her ear. The pickup is quick, and most of the thumb is hidden once she grips the phone. At phone size the sweat bead and the shift of her pupils in the wide shot are easy to miss. The angle of her head carries that glance. I checked the timing against the supplied song frames without audio.
