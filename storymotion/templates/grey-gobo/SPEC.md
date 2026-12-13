# Template `grey-gobo` (Grey gobo product)
Reference reel: DWbRdy8CUOf (Red Bull lifestyle, 7 s, ONE TAKE). Family: product. Energy: medium.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: premium product / brand breakdown; light itself moves
- Best for: product and brand breakdowns, ingredients / parts explainers, lifestyle and beverage-style stories

## What the reel is (design notes written while building it)
> LOOK grey-gobo  <- DWbRdy8CUOf (Red Bull lifestyle, 6.9 s, ONE TAKE, no cuts). Ground #CFCFCF with big blurred leaf / window GOBO shadows drifting the whole time (the light moves) + black 6-petal flower gobos cropped at corners
> turning 0.3 deg/frame. The hero tumbles in from the bottom-left (blurred, rotating -40 -> -8) and settles with a soft long shadow; a thick blue ribbon draws itself across behind it; tiny italic serif setup + bold EXTENDED sans key
> (or light tracked caps); dashed half-ring that keeps rotating; three dotted circles with small italic labels pop in one by one. Words go grey -> black as spoken. Scenes only cross-fade under the same moving shadows.

## World / ground
#CFCFCF with big blurred leaf / window gobo shadows drifting the whole time + black 6-petal flower gobos cropped at corners turning 0.3 deg / frame; a thick blue ribbon draws itself behind the hero; dashed half-ring rotates; dotted circles with small italic labels pop one by one

## Palette
- grey `#CFCFCF`
- blue_ribbon `#2D6BFF`
- ink `#111111`
- black `#000000`

## Type
- setup: Playfair Display Medium Italic 50 px, grey -> ink as spoken
- key: Montserrat ExtraBold extended (or Poppins Medium tracked caps for the 'light' variant)

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: NO cuts: cross-fade only, everything in one drifting frame
- World push: 1.1 %/s
- Entries settle in 10 f, then keep drifting; an event every ~2 s (4.3 per 10 s); longest still 0.07 s
- Words / key: words grey -> black as spoken
- Hero: realistic product cut-out with a soft LONG shadow, tumbles in then idles

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 shadows already drifting, 0.2 hero tumbles in from bottom-left (rotating -40 -> -8, blurred), 0.6 ribbon draws, 1.0 key slides in, 1.6 half-ring

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: none in the reference (use a very quiet bed); bed about 0 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Variety rule (owner 2026-12-13: "every scene is the same: the blue line always from one side, the object always from one side")
Every card needs its OWN ribbon (kind `wave` / `diag` / `arch` / `vert`, drawn from the left OR right end, different height) and its OWN hero entry (from the left, right, above, below or a corner, different start rotation; a drop from above may squash on landing). Never the same entry twice in a row, never the same ribbon side twice in a row. Key words alternate their slide side. In a multi-object card each object comes from a different side. The loop cards (first and last) keep the same FINAL pose, not the same entry.

## Do not
a ribbon that always draws from the same side, a hero that always tumbles in from the same corner, rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
