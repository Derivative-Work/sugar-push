# Local video models that could keep the joined hands and give them real skin (2026-12-25)

Human interventions 113: "investigate other (potentially older) options for local video models that can keep more photorealism on the hands without separating them". Web research by a research agent (about 9 minutes, 130 page reads and searches), read and spot-checked by the agent. Nothing was downloaded or run. **P** = primary source, **C** = community or blog, **I** = inference.

**Short answer:** no open model is documented to keep an impossible anatomy, so every option needs a test on S12.2a. Three routes look best: an LTX-2.3 add-on made for "3D render to photoreal"; Wan 2.2's low-noise half used as a light refiner; and one accepted still carried through the shot by the render's own exact motion.

## Worth testing, in this order

| # | What | Why | New files | Licence | Main risk |
|---|---|---|---|---|---|
| 1 | LTX-2.3 with [3DREAL-light](https://huggingface.co/fal/LTX-2.3-3DREAL-LoRA) | takes the raw render as its reference and is made to keep composition, camera and layout; "light" stays closest (P) | 0.16 GB | the card says only "other"; the question about terms there has no answer seen | it starts from full noise by default, so it may repair the hands; no independent test on hands |
| 2 | [Wan 2.2](https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged) T2V 14B, low-noise expert alone, started from the render at denoise 0.2 / 0.3 / 0.45 | the [Ditto paper](https://arxiv.org/html/2510.15742) uses exactly this step to add texture with "minimal, semantic-preserving adjustments" (P); practitioners use it for skin (C) | 14.3 GB (the text encoder and VAE are here already) | Apache 2.0 | the same trade-off as FLUX.2: more skin, less merge |
| 3 | Wan 2.2 VACE-Fun, low-noise expert, with the grey render or its depth as control | a structure lock might allow more noise before the shape drifts (I); best edges but one in [RenderBench](https://arxiv.org/html/2610.08684) (P) | 17.3 GB (not beside 2: over the disk limit) | Apache 2.0 | nobody reports this combination |
| 4 | One accepted FLUX.2 still carried through the shot: [EbSynth](https://github.com/jamriska/ebsynth) with Blender's exact position, normals and shading as guides, or the still projected on the hand's mesh | only one or two stills have to come out right, and the shape can't change | none (code only) | public domain, with a patent notice | highlights stick to the skin; joins between keys |
| 5 | SeedVR2 7B-sharp as a last pass | adds crisp detail (P) | none, on disk | Apache 2.0 | crisp, not necessarily skin |
| 6 | [Ditto sim2real](https://huggingface.co/QingyanBai/Ditto_models) on Wan 2.1 VACE | trained to turn stylised video back into real footage, with depth as its guide (P) | 6.1 + 14.5 GB and a node pack | CC BY-NC-SA 4.0, code for research only | redraws everything |

**Recipes to start from**
- **1:** the LTX pack's own `LTX-2.3_V2V_ICLoRA_Single_Stage_Distilled` workflow with the add-on at 1.0 and the prompt starting `3DREAL`, 81 frames at 1280 x 704. Then start from the encoded render instead of noise, at sigma 0.909 and 0.725, and hold the first frame to an accepted still. **Hard masks only:** soft ones shift colour on LTX ([measured on 2.5](https://qiita.com/masahiroteraoka/items/b301595b236e703c7747), C; expected on 2.3, I).
- **2:** render encoded, shift 5, Euler, 6 steps, CFG 1 with the speed LoRA at 0.7; the hands held lower with a latent noise mask and Differential Diffusion. Denoise 0.8 and above gives a different picture (C).
- **3:** control strength 1.0, latent from the render, start sigma 0.80 to 0.87, 6 to 8 steps.
- **4:** keys at frames 0, 40 and 80; then 2 at a low denoise to settle flicker and highlights.

## Left out, and why

| Option | Verdict |
|---|---|
| MiniMax H3 | the licence excludes the US (C) |
| HunyuanVideo, 1.5 | the licence reportedly bars showing outputs in the EU, UK and South Korea: a problem on YouTube (C) |
| Cosmos-Transfer 2.5, DiffusionRenderer (Cosmos) | 65 GB of video memory; 56 GB of weights |
| DiffusionRenderer (SVD) | 512 x 512, 24 frames; nothing on skin |
| RealMaster | the closest idea; no weights found |
| Wan 2.1 14B and VACE 14B, Wan 2.2 5B, Fun Control, Wan Animate | the 2.2 low-noise options do the same better, or it is the wrong tool |
| Wan 2.1 1.3B with a [tile control](https://huggingface.co/spacepxl/Wan2.1-control-loras) | a cheap extra (0.4 GB): a real video tile control on a small model |
| LTX-2.5 Refine-Details | keeps the shape exactly but can't add detail that isn't there; a new 22B base |
| FlowEdit on Wan | best in its [benchmark](https://arxiv.org/html/2503.13684v2) (P); no maintained video node found |
| TokenFlow, VideoGrain, Go-with-the-Flow, Lucy Edit, FlashVSR | beaten, or made for something else |
| SDXL with a tile ControlNet | strict in each frame but flickers: for stills only |
| CogVideoX, Mochi, SkyReels, LTX 0.9.x, Diffusion-as-Shader, Light-A-Video, IC-Light, EditVerse, STAR, Upscale-A-Video, VEnhancer, SUPIR | not looked at closely; nothing found that would put them higher |

**Skin LoRAs:** `TheBurgstall/LTX-2.3-skin-hair` (0.35 GB, LTX-2 community licence) for LTX. For Wan, "Polyhedron" advertises "perfect hands", which is the opposite of what these shots need. None found for FLUX.2 [dev]. No card says whether it changes anatomy.

## Not known
- Whether any of these keeps fused hands: the evidence is all on ordinary scenes.
- "Wan gives more natural skin": practitioners say so; no controlled comparison found.
- Time and memory on this machine; how ComfyUI maps a mask per frame onto Wan's groups of four frames.
- The Hunyuan and MiniMax terms come from summaries, not from the licences themselves.

**Spot-checked at the source by the agent:** the 3DREAL files, sizes, wording and licence field; the Wan 2.2 low-noise file sizes (14.3 and 17.3 GB); the skin LoRA's size and licence field.
