# Sitting out

The bow on each shoe lends one end to a dance. The two lines draw partners who find each other on the light at her feet, rock away and let go. By the time she counts, the bows are ordinary bows again. I wanted those few frames of contact to be the one thing the photographed hand never gets.

## Drawing and timing

I drew the six poses in Python with Cairo paths and compared them together before animating. The close shots use the same curls, hoop, nail colour and two-tone Oxfords as the wide shot. I used warm cut shadows and a little edge light against violet. The mint light comes from the slot and the phone.

The chair takes her weight on 5801. Her hand braces on her knee, her head follows the drop, and she tries to sit tall before folding forward again. One hand closes over the shaking wrist. A bead of sweat falls on the other hand on 5925. She picks up the vibrating phone from her lap and speaks into it. The laces meet on 6086. The tapping shoe pivots on the back edge of its heel, with the second lift higher. Her fingers settle at her collarbone as she looks from the offered palm to the person beyond it.

The cut points follow the supplied song frames. This is a silent picture master. The hand plates are at their native size and colour, offset 138 pixels down throughout. The caption uses the supplied Jost at weights 600 and 410 with a 37-pixel capital H. The numbers use the same font.

## Rebuild

Run `./make/run.sh` from this directory. Keep the supplied `given` directory beside `out`. The script uses the system Python with Pycairo and Pillow, then FFmpeg and ffprobe. It renders on the CPU, checks the numbered PNGs, caption area and count changes, writes four frames per shot to the sheet, and encodes the movie with libx264 at CRF 14.

## Checks

I inspected the poses together, consecutive frames around contacts and blinks, full-size crops of joints, eyes, fingers and shoes, and 426 × 240 reductions. The passes caught an arm crossing her face on landing, a doubled phone edge, a wrist seam and a change of light behind the caption. I revised those before delivery.

I decoded the finished H.264 and compared all 488 frames against the corresponding PNGs. The movie is 1920 × 1080, square pixels, 30 fps, 16.267 seconds. I checked the entire caption area for changes across frames 5966–6046 and confirmed the counts first appear at 6172 and 6188. For all 61 frames of the last shot, I compared each PNG with the fresh drawing composited with its supplied hand plate. All matched pixel for pixel.

## Limits

The reach is the most compressed action. Her hand turns the phone from nearly flat to upright in a few frames and the far side of the grip is hidden. In the wide shot some of the change of arm length stands in for foreshortening. The small sweat bead is easy to miss on a phone. I checked the performance against the frame cues without the song audio.
