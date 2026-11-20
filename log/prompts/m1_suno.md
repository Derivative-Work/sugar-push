# M1: Suno take (run by the human)

Clip `54c628ec-7255-419c-b7d6-f29bacbb0159` ("The Hands Don't" on Suno), https://suno.com/s/VuS4cHESHr06abc4,
created 2026-11-18T16:36:16.827Z, `batch_index` 1 (the second take of its batch). Record: `docs/suno/clip.json`.
Lyrics as pasted: `lyrics/as_pasted.txt`.

## Settings

Model v6 (`chirp-hawk`), task `gen`, not instrumental, 259.28 s. Sliders: `style_weight` 0.8, `weirdness_constraint`
0.8, `aug_creativity` 3. No seed is exposed. Stems available (`has_stem`).

## Style prompt as used (verbatim, `metadata.tags`)

```
Psychedelic indie pop with alt-R&B soul; high, light upper-register husky soulful falsetto, hushed and close-mic, intimate and sensual; low whispered doubles, soft harmony pads under the chorus, final chorus stacked into a choir of one voice; hard-hitting hip-hop bassline up front, in-the-box drum samples, earthy wooden percussion (woodblock, claves, guiro, shakers), kitchen-utensil and toy percussion, xylophone and pizzicato strings, dark deep synths, clean electric guitar slipping between electronics; field ambience and dripping reverb that melts at the edges; sparse groove-driven electronic arrangement, 92 bpm, lazy swing, bass-and-snaps breakdown, bassless pizzicato bridge, playful, gorgeous and dark.
```

## Exclude as used (verbatim, `metadata.negative_tags`)

```
horror, cinematic, trap hi-hats, EDM drop, heavy distortion
```

## The brief's style prompt (verbatim, rev 17)

```
psychedelic indie pop with alt-R&B soul, 92 bpm, sparse groove-driven electronic arrangement, hard-hitting hip-hop bassline up front, in-the-box drum samples with a lazy swing, earthy wooden percussion (woodblock, claves, guiro, shakers), found-sound percussion from kitchen utensils and toy instruments, xylophone and pizzicato strings, dark deep synths, clean electric guitar slipping between the electronics, dripping reverb that melts at the edges, husky soulful falsetto, intimate and sensual, final chorus stacked into a choir of one voice, low whispered doubles, playful, gorgeous and dark
```

Differences: the used prompt groups the ingredients by voice, rhythm and space, and adds a vocal direction ("high,
light upper-register … hushed and close-mic"), "soft harmony pads under the chorus", "field ambience", and the two
section cues from the lyric tags ("bass-and-snaps breakdown, bassless pizzicato bridge"). "Found-sound percussion from
kitchen utensils and toy instruments" became "kitchen-utensil and toy percussion". The exclude list is the brief's,
verbatim. No band, album or song name appears in either (brief: kept out of prompts and lyrics).

## Lyrics as pasted

The brief's lyrics (rev 17) verbatim, plus one tag line under the intro tag, `[Mallets, finger snaps, lazy groove]`,
carried over from the third lyric draft in the planning chat (message 18). `diff` against the brief's lyrics block
shows only that line.
