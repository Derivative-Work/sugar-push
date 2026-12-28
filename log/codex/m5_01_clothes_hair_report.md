# S2.2 · Dancing couple

[Play the shot](preview.mp4) · [521](stills/frame_521.png) · [560](stills/frame_560.png) · [590](stills/frame_590.png) · [619](stills/frame_619.png) · [Full length](angles/side_560.png) · [Reverse](angles/reverse_590.png)

Open [couple_codex.blend](couple_codex.blend) in Blender 5.2.6. It opens on frame 560 in the original camera. The range is 476–621 at 30 fps, with the cut at 521–619. I reopened the file with scripts disabled. There are no external file dependencies, linked libraries or add-ons.

The four stills and silent preview use the keyed camera, lights and floor in the supplied scene. The full ballroom is absent from that scene. I kept the framing and depth of field. The stills have motion blur off for inspection. The file and preview use the original half-frame shutter. Two temporary viewpoints show the shoes and back of the hair in `angles/`. They leave the saved scene untouched.

## What changed

- **Her clothes.** I reused the fitted patterns and UVs, removed the old allowance for the hair shell and subdivided twice. I shaped the cotton at the elbows, shoulders, underarms, back, placket and tuck. The jeans pull diagonally at the hips, compress behind the knees and stack over the trainers. Buttons, thread, belt loops and brass rivets follow the fabric.
- **His clothes.** I added broader folds for wool, fitted the cuffs, added lined hip pocket flaps and gave him a white shirt and plain dark tie. The lower front hangs more from the chest. The mean back hem moves an extra 20 mm sideways and 16 mm fore and aft during the cut, measured against the subdivided source in hip coordinates.
- **Movement.** The folds are mesh geometry driven by joint angles, reach and acceleration. Damped springs and smoothing let the cloth settle. I fitted collars to the exposed skin and used moving cross sections to keep cuffs clear of thumbs and trouser breaks over shoes. Cotton, denim and wool have different grain, sheen and roughness.
- **Her hair.** 11,340 tapered curves follow 756 guides in overlapping layers, with loose wisps at the temples and ends. Acceleration at the nape drives damped swings with different timing by layer. The average tip moves 158 mm side to side and 70 mm fore and aft relative to her upper spine during the cut.
- **His hair.** 39,852 tapered curves grow in groups from sampled scalp points. Coil pitch, direction, length and colour vary. Density tapers at the temples, ears and nape.
- **Shoes and skin.** I masked the shoe markings with material patches. I kept the original pigmentation, masks, faces and rigs and adjusted skin roughness, pore detail, scattering, contact shading and eye highlights.

## Bringing it into the ballroom

Append **NEW** at the source world coordinates and frame numbers. Keep the actors and rigs. Hide the six originals named in **REPLACES** in both viewport and render, as in this file. The skin and eye material edits live on the original actors. Appending NEW alone leaves the destination skin and eyes unchanged.

Keep all nine objects in NEW, including the non-rendering **Follow | Baked guides**. Clothes, trim, shoes and guides have per-frame shape keys. The curls have baked head transforms. A stateless Geometry Nodes modifier transfers guide positions to her strands and maintains length. No simulation has to run on playback.

## Checks on the reopened bake

I measured all 146 integer frames and rendered all 99 frames of the cut. I also inspected closer views of the hands, hairlines, cuffs and ankles.

- Body and shoe vertices matched the source exactly on both dancers, including the heads and hands. The largest garment difference from its intended bake was below 0.001 mm. The largest change in any long strand's total control polygon length was 0.00066 mm.
- Triangle tests found **zero intersections** between the two outfits, between either outfit and either evaluated skin or shoe mesh, or between the lower jacket and trousers. The smallest sampled distance from a partner's skin vertex to clothing was 14.69 mm at 522. From palm and finger vertices to their own clothing it was 20.88 mm in the cut and 17.33 mm including run-up.
- A separate depth test compared original and new clothing from the camera at 1280 × 720. It found **zero newly hidden hand or wrist samples**. This uses one sample per pixel, skin triangles centred at least 10 mm along the hand from the wrist joint, and no blur or hair.

Largest single-frame movement in millimetres, with the arrival frame in parentheses

| Measurement | 476–621 | 521–619 |
|---|---:|---:|
| Her clothes | 92.71 (490) | 65.69 (611) |
| Her subdivided source | 92.19 (490) | 65.77 (611) |
| His clothes | 74.51 (493) | 31.37 (616) |
| His subdivided source | 74.48 (493) | 31.30 (616) |
| Her change in added cloth displacement | 8.36 (489) | 3.68 (607) |
| His change in added cloth displacement | 8.14 (496) | 5.38 (616) |
| Long hair control point | 44.97 (587) | 44.97 (587) |

During the cut the largest change in a single cloth edge length was 1.55 mm for her and 1.15 mm for him. At every step, 99% of edges changed by at most 0.35 mm and 0.24 mm respectively.

## Limits

- This pose-driven bake can repeat similar creases. There is local stretch and pinching at tight bends, especially the inner elbows and bunched denim. The hip flap can show the old pocket crease and the jacket front flares on deep bends.
- The original masks remove much of the body under the clothes. Tests cover evaluated skin at whole frames. They cannot rule out contact between samples, inside every fold or against an unmasked body.
- Her hair uses a soft shoulder and back boundary. Individual strands can cross or graze the shirt. His short curls move as one with his head. Denoising and soft focus merge fine strands, especially in the preview.
- The faces and finger poses retain some stiffness. Fingers sometimes separate. Her right shoe bends sharply at the toe around 484 in the recorded run-up. I preserved that motion. Shoe texture patches show close up. The shot crops the feet and sometimes the ends of her hair.
- The full ballroom lighting and the downstream video model remain untested.

## Rebuild

Run `bash out/make/run.sh all` from the supplied project folder. It overwrites the outputs and creates disposable files in `work/`. Separate commands are `build`, `check`, `stills`, `preview` and `angles`. The scripts use the supplied Blender in background mode, its Python and NumPy, and the local C++17 compiler with OpenMP. Only the preview needs FFmpeg.

Wall times for this 146-frame bake on the supplied machine are below. Several checks and renders shared the CPU. I spent about 55 minutes including fitting trials, test renders and review.

| Step | Elapsed |
|---|---:|
| Read poses, refine both cuts and sample skin and shoes | 10.4 s |
| Compile the drape code | 0.5 s |
| Fold and settle both outfits | 1.9 s |
| Fit cuffs, coat and waistband | 1.8 s |
| Fit collars | 5.2 s |
| Fit hems over footwear | 2.7 s |
| Solve long hair guide motion | 1.4 s |
| Assemble both grooms, clothes, trim, materials and keys, then compress and save | 3.6 s |
| **Complete build** | **27.4 s** |
| Reopen and check motion, garment contacts and hair lengths | 68–76 s |
| Check jacket against trousers | 2.5–4.8 s |
| Compile and run hand visibility test | 35 s |
| Four 1280 × 720 PNGs, 64 samples per pixel, Cycles CPU | 47 s at 22 threads, 91 s at 10 threads |
| Two 940 × 1050 inspection angles, 48 samples per pixel | 26 s |
| Silent 768 × 432 preview, 12 samples per pixel, H.264 | 175 s |

I also tested a separate bake of frames 552–563 and ran the checks after moving its intermediate files aside.

For another shot set `SOURCE`, `BLEND`, `START` and `END` and run `build` then `check` in the same environment. Include run-up. Give `stills` explicit frames and `preview` a first and last frame. Paths are relative to the project folder. Change `OPEN` for the starting view. Set `SIDE` and `REVERSE` for inspection frames and adjust the viewpoints in `angles.py` as needed.

The scripts assume the same names in `shared.py`, body proportions, rest axes, topology, masks, UVs, metre scale and 30 fps. Rebuild after changing the source. Check fit and swing on new poses. The second range in the printed measurements is specific to this cut.
