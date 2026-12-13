# Template `mono-noir` (Mono noir (black + light grey + red))
Reference reel: DRhMbt3icun (life moves fast / discipline, 21 s). Family: dark-noir. Energy: high.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: serious, intense, aspirational; alternating black and grey worlds
- Best for: discipline / mindset / business lessons, conflict and war stories, anything with many symbols

## What the reel is (design notes written while building it)
> LOOK mono-noir  <- DRhMbt3icun (life moves fast / discipline, 21 s). Black cards and light-grey cards ALTERNATE. LIGHT card = #EDEDED + faint grid + barcode top-left + big soft grey arcs (blurred thick rings, 22 % black) sweeping +
> black 6-petal flower gobos rotating in the corners. DARK card = black + a huge grey ring turning behind the hero (+ a warm bulb glow that flickers on one card). Type: red Pinyon SCRIPT for the one emotional word, grey Playfair
> italic setup, Oswald bold condensed black/red keys, ONE blackletter word per film, pink highlighter bar, iOS-style notification bubbles that stack one by one, a framed photo hanging on two wires that swings.
> Words enter with a short blur and 10-15 % slide. "cut" between cards (alternating world is the contrast).

## World / ground
black cards and light-grey cards ALTERNATE; light = faint grid + barcode top-left + big soft grey arcs (blurred thick rings 22 %) + black 6-petal flower gobos turning in the corners; dark = huge grey ring turning behind the hero + warm bulb glow that flickers

## Palette
- light_grey `#EDEDED`
- mid_grey `#9A9A9A`
- black `#000000`
- red `#E0262E`
- pink `#F7B6C9`
- warm `#FFB347`

## Type
- script: Pinyon Script red for the ONE emotional word
- setup: Playfair Display Medium Italic grey
- key: Oswald Bold black or red
- blackletter: UnifrakturMaguntia, ONE word per film

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: hard cut + hit; framed photo on two wires that swings, iOS-style notification bubbles stack one by one then get a red badge, pink highlighter bar
- World push: 5.4 %/s
- Entries settle in 6 f, then keep drifting; an event every ~2 s (5.3 per 10 s); longest still 0.10 s
- Words / key: words blur + 10-15 % slide; keys slide from the side
- Hero: realistic or B&W cut-out; on dark cards a ring behind it, on light cards a hanging frame

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 black card, 0.3 setup, 0.6 red script word blurs in, 1.0 hero, 1.6 ring turns, 2.2 cut to the grey world

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: pop x4 (+ a hit on cuts); bed about -6 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Do not
rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
