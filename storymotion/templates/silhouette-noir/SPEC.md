# Template `silhouette-noir` (Silhouette noir)
Reference reel: Da6iof3oWAl (3 coins, 15 s). Family: dark-noir. Energy: calm.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: still, psychological, premium; energy only from type and small pops
- Best for: psychology / money / decisions / 'inside your head' topics, 3-point lessons, lists

## What the reel is (design notes written while building it)
> LOOK silhouette-noir  <- Da6iof3oWAl (Portuguese "3 coins", 14.8 s, the STILLEST reel: energy only from type + small pops). White world with a pure BLACK silhouette hero (duotone black/black, soft grey edge shadow), a thin RED sine line
> crossing the frame and flowing forever. Type = small italic DIDONE setup (Bodoni Moda Bold Italic) sitting TOUCHING a bold RED sans key (Poppins ExtraBold); the key arrives huge + stretched + blurred ("pull") and snaps small.
> RED -> BLACK gradient wipe slides down into a BLACK world (white silhouette, white didone); then icons drop one by one into a vertical list, each with a soft red glow, joined by a red line. Hard cuts between worlds.

## World / ground
white world with a pure BLACK silhouette hero (duotone black / black + soft grey edge) and one thin red sine line flowing forever; RED -> BLACK gradient wipe slides down into a black world (white silhouette); then icons drop one by one into a vertical list with a soft red glow each, joined by a red line

## Palette
- white `#FFFFFF`
- black `#000000`
- red `#E0262E`
- ink `#111111`

## Type
- setup: Bodoni Moda Bold Italic (didone) small, black / white
- key: Poppins ExtraBold RED, sits TOUCHING the didone line; arrives huge + stretched + blurred and snaps small

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: hard cuts between worlds + the wipe
- World push: 0.5 %/s (the stillest look: do not add motion, add micro pops)
- Entries settle in 9 f, then keep drifting; an event every ~2 s (4.0 per 10 s); longest still 1.10 s
- Words / key: key 'pull' reveal, setup blur
- Hero: black silhouette (white on black cards); icons on black with red glow

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 silhouette + red line, 0.3 didone setup, 0.7 red key pulls back, 1.4 red brain / blob fades in, 2.0 icon pop

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: pop x2 (very sparse); bed about -14 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Do not
rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
