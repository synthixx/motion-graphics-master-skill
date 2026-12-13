# Template `ink-one-take` (Ink one-take)
Reference reel: DcL6By1z4QE (Einstein, 51 s). Family: calm-light. Energy: calm.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: elegant, intellectual, one continuous world; the least cut-driven look
- Best for: science / history / biography stories, ideas, quotes, 'the mind of ...' films

## What the reel is (design notes written while building it)
> LOOK ink-one-take  <- DcL6By1z4QE (Einstein, one continuous world). Lavender radial vignette ground that never changes, duotone navy B&W cut-outs on an invisible floor with a soft
> navy cast shadow, satellites popping one by one, thin white floor ellipses, pixel-mosaic materialise, world push 1.2-2.8 %/s, Oswald navy keys typed letter by letter,
> tiny italic condensed connectors, text above / below the hero alternating, objects persist between cards, no hard cuts (long cross-fades).

## World / ground
lavender radial vignette that never changes; duotone navy cut-outs on an invisible floor (thin white floor ellipses + cast shadow); the whole world pushes 1.2-2.8 %/s; one object persists between cards

## Palette
- lavender `#E4E6FB`
- edge `#5D66B4`
- navy `#24266E`
- navy_dark `#1F2160`
- navy_light `#EDF0FC`

## Type
- key: Oswald SemiBold navy, typed letter by letter (1.3-1.6 f / letter, 5 f blur tail)
- connector: Instrument Serif Italic 30 px, fades in as spoken

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: NO cuts: long cross-fades (18 f), satellites pop one by one
- World push: 1.2-2.8 %/s
- Entries settle in 8 f, then keep drifting; an event every ~2 s (5.4 per 10 s); longest still 0.13 s
- Words / key: keys typed letter by letter
- Hero: duotone (black -> navy, white -> pale), 45-80 % width, entry = 10x10 mosaic materialise + scale 0.92 -> 1

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 vignette + first hero materialises (pixel-mosaic 14 f), 0.5 setup connector, 1.0 key types, 1.6 satellites pop (3), 2.2 floor ellipse

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: pop x5 (materialise on hero entry, small pop per satellite, shimmer on the last key); bed about -7 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Do not
rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
