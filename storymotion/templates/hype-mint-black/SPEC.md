# Template `hype-mint-black` (Hype mint / black (prop parade))
Reference reel: DbYVAiyphBu (views -> clients, 15 s). Family: hype-light. Energy: high.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: loud, punchy, social; overshoot allowed, whooshes on cuts
- Best for: hot takes, lists, 'stop doing X', growth / creator / marketing hooks

## What the reel is (design notes written while building it)
> LOOK hype-mint-black  <- DbYVAiyphBu (views -> clients, 15 s, the high-energy one). Two worlds alternate every 1-2 cards: LIGHT (white -> mint #D9F0DC) and BLACK; black cards carry NEON glow type
> (red #E0262E or green #22D33A, 30-40 px glow of the same colour). Big black/red 4-point blades cropped at two opposite corners rotate slowly on light cards; thick green swoosh; crop marks.
> Realistic cut-outs with LONG soft shadows (light from top-left, 40 px blur); objects pop 0.6 -> 1.05 -> 1 with blur; red italic didone / bold condensed keys; tiny script connectors; pink highlighter; caution tape.
> Hard cuts (or a fast push). Most energetic template: overshoot allowed, whooshes on cuts.

## World / ground
two worlds alternate every 1-2 cards: LIGHT (white -> mint) with big black / red 4-point blades cropped at two corners, BLACK with neon red / green glow type; thick green swoosh, crop marks, pink highlighter, caution tape, '?' marks, green ticks

## Palette
- white `#FFFFFF`
- mint `#D9F0DC`
- red `#E0262E`
- red_dark `#CF1F2A`
- green `#22D33A`
- pink `#F7B6C9`
- black `#000000`

## Type
- key: Bodoni Moda Bold Italic (red) or Oswald Bold condensed; neon glow on black
- connector: Pinyon Script tiny
- setup: Poppins Medium 54 px

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: hard cuts (or a fast 5 % push), whoosh on cuts
- World push: 9 %/s (the fastest)
- Entries settle in 8 f, then keep drifting; an event every ~2 s (5.9 per 10 s); longest still 0.40 s
- Words / key: objects pop 0.6 -> 1.06 -> 1 with blur
- Hero: realistic cut-out with LONG soft shadow (light from top-left, 40 px blur)

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 blades turning, 0.2 hero pops, 0.5 key slams, 1.0 '?' marks, 1.4 cut to black world, 2.0 neon key

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: pop x7 (+ whooshes allowed); bed about -11 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Do not
rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
