# Template `colour-fields` (Colour fields (biography world-hop))
Reference reel: DaFpCXMTmnc (Nvidia 'He said no', 34 s). Family: hype-light. Energy: high.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: cinematic, dramatic, relentless: a cut every ~0.6 s, background colour changes EVERY card
- Best for: biography / drama / 'he said no' stories, founders, rivalries, big turning points

## What the reel is (design notes written while building it)
> LOOK colour-fields  <- DaFpCXMTmnc (Nvidia "He said no", 34 s, the fastest edit: a cut every 0.6 s). The BACKGROUND CHANGES EVERY CARD as a full-colour field: lime green, grey sky with clouds + a green field, deep red with big diagonal
> ghost stripes and a huge faint word at the bottom, a dark-red spotlight. Realistic cut-outs; scenes are BUILT IN LAYERS (object arrives, then the floor / stool rises under it, then the landscape fades in, then clouds drift).
> Huge condensed bold keys sit BEHIND the hero (text under object = depth), yellow label chips with dashed outline, numbers roll with blur, thin red/white wireframe hexagons spin around the hero, hits + booms on the cuts.

## World / ground
a full-colour field per card (lime / grey sky + clouds + green field / deep red with diagonal ghost stripes and a huge faint word / dark-red spotlight); scenes build in layers: object arrives, then floor, then landscape, then clouds drift

## Palette
- lime `#B6F23A`
- sky `#C9D1D8`
- field `#5C9A2E`
- deep_red `#8E0F18`
- red `#E3263A`
- yellow `#FFD21F`
- ink `#16110F`

## Type
- key: Oswald Bold huge, BEHIND the hero (text under object = depth)
- chips: Poppins Medium 36 px on yellow dashed chips
- numbers: Oswald, rolling with blur

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: hard cuts; thin red / white wireframe hexagons spin around the hero
- World push: 6 %/s
- Entries settle in 12 f, then keep drifting; an event every ~2 s (4.9 per 10 s); longest still 0.07 s
- Words / key: key pops; numbers roll
- Hero: realistic cut-out in front of the key word

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 coloured field, 0.15 hero lands, 0.4 key behind it, 0.6 cut to next field, 1.0 chip, 1.4 cut

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: pop x11, hits + booms on the cuts; bed about -10 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Do not
rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
