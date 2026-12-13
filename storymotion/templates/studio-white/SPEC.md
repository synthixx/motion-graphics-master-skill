# Template `studio-white` (Studio white)
Reference reel: Da0DayIpsie (attention / clarity, 26 s). Family: calm-light. Energy: medium.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: clean, modern, product-grade; quiet confidence
- Best for: productivity / AI / focus / clarity topics, SaaS and tool films, 'how to think' lessons

## What the reel is (design notes written while building it)
> LOOK studio-white  <- Da0DayIpsie (attention / clarity, 26 s, 60 fps). Pure white #FDFDFD, one green #22C55E (+ pale #BADBB7), black; very faint thin green ring outlines drifting at the edges,
> a soft green radial glow behind key words. Inter Medium black setup + the SAME size italic serif (Instrument Serif) in green directly under it, letters typed with a short blur tail; never bold, never huge
> except the opening word, which fills the screen blurred and PULLS BACK to a small sharp word. Scene to scene = whole-frame camera whip with directional blur (no fades). Never still: a giant clock hand
> sweeps a green arc, a countdown ring fills while the number rolls, green hexagon icons pop with leader lines, pills zig-zag.

## World / ground
pure white; very faint green ring outlines drifting at the edges; soft green radial glow behind key words; hexagon icons with leader lines, countdown ring, review cards, pills zig-zag

## Palette
- white `#FDFDFD`
- green `#22C55E`
- pale_green `#BADBB7`
- black `#111111`

## Type
- setup: Inter Medium black 3 % h
- accent: Instrument Serif Italic, SAME size, green, directly under the setup (typed)
- open: first word fills the screen blurred then pulls back

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: whole-frame camera whip with directional blur (no fades), 18 f
- World push: whip travel + slow rings
- Entries settle in 10 f, then keep drifting; an event every ~2 s (4.2 per 10 s); longest still 1.20 s
- Words / key: letters typed with a short blur tail
- Hero: clean glossy icon / 3D object on white, hexagon frame, leader line

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 giant blurred word, 0.4 pulls back to small sharp word, 0.9 serif accent types, 1.5 hexagon icon pops, 2.0 whip

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: tick x11, pop x9, whoosh x5 (the only look with real whooshes); bed about -33 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Do not
rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
