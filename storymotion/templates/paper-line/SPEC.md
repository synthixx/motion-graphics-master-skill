# Template `paper-line` (Paper line (traveling infographic))
Reference reel: DQJpPf9Dyy- (finance infographic, 59 s). Family: calm-light. Energy: medium.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: clean, trustworthy, data-led; the camera travels down one long page
- Best for: money / business / how-it-works explainers, numbers and comparisons, timelines

## What the reel is (design notes written while building it)
> LOOK paper-line  <- DQJpPf9Dyy- (finance infographic, 59 s). Flat cream #FAF9E9, only orange #EE6A12 + black (+ one blue highlighter bar), Poppins only.
> Camera TRAVELS along one long infographic: cards glide vertically with strong directional blur then settle; a black 2 px timeline stem with pills; numbers count up
> with blur; charts grow from dashed ghost outlines; words go grey 40 % -> full colour as spoken; halftone / duotone cut-outs; 2 hard hits in the hook, then sparse ticks.

## World / ground
flat cream page; black 2-3 px timeline stem at x 170 with ring dots + pills; charts grow from dashed ghost outlines; count-up counter; blue highlighter wipe

## Palette
- cream `#FAF9E9`
- orange `#EE6A12`
- peach `#F6CFB5`
- ink `#111111`
- blue_highlight `#4A86E8`
- grey `#8E8D84`

## Type
- setup: Poppins Medium 3 % h, grey 40 % -> ink as spoken
- numbers: Poppins ExtraBold, count up with blur over 26 f

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: vertical glide with directional blur (30 f, soft-start soft-stop), constant 0.6 px/f scroll, 2 hard hits in the hook then sparse ticks
- World push: camera travel
- Entries settle in 10 f, then keep drifting; an event every ~2 s (4.4 per 10 s); longest still 2.60 s
- Words / key: words grey -> ink as spoken, numbers count up
- Hero: full-colour or halftone cut-out with warm contact shadow; icons / charts are built in code

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 stem already drawn, 0.3 counter starts, 0.8 first pill, 1.2 hit + chart bar grows, 2.0 first glide

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: pop x14, boom x2, tick on counts; bed about -9 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Do not
rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
