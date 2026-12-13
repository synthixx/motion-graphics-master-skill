# Template `lime-cut` (Lime cut (paper-cut layers))
Reference reel: DX_iGShgfL0 (RAM / TurboQuant, 35 s). Family: hype-light. Energy: high.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: techy, confident, fast; two worlds switched by a hard cut
- Best for: tech / AI / numbers explainers, product breakdowns, 'how X works'

## What the reel is (design notes written while building it)
> LOOK lime-cut  <- DX_iGShgfL0 (RAM / TurboQuant, 34.7 s). Two worlds: LIGHT = flat grey #E0E0E0 with paper-cut LIME (#C6F24E) layers waving in from the corners (real soft drop shadows),
> studio print dressing (tiny vertical side text, small down-arrows); DARK chapter = radial dark green -> black with a blurred lime ribbon, switched by a HARD CUT on a sentence start.
> Geometric sans: 500 small setup, 800 numbers / keys (big only for numbers), lime highlighter bar under the lower half of a word, pills that fill (grey placeholder first), 3D floating hero.

## World / ground
LIGHT = flat grey with lime paper-cut layers (real soft drop shadows) waving in from the corners + tiny vertical side text; DARK chapter = radial dark green to black with a blurred lime ribbon

## Palette
- grey `#E0E0E0`
- lime `#C6F24E`
- dark_green `#3A4F12`
- charcoal `#1B1B1B`
- mid_grey `#8A8A8A`

## Type
- setup: Montserrat Medium 4 % h
- key: Montserrat ExtraBold (big only for numbers)
- aside: Instrument Serif Italic

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: HARD CUT on a sentence start (light <-> dark), pills that fill (grey placeholder first), 3D floating hero
- World push: 3.5 %/s
- Entries settle in 6 f, then keep drifting; an event every ~2 s (4.3 per 10 s); longest still 0.20 s
- Words / key: lime highlighter bar under the lower half of the key
- Hero: glossy 3D-looking object, floats and tilts, contact shadow; numbers are 3D numerals built in code

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 lime layers already waving, 0.2 setup, 0.5 hero pops, 1.0 key + highlighter, 1.5 pill fills, 2.0 hard cut to the dark chapter

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: pop x12, whoosh x1; bed about -8 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Do not
rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
