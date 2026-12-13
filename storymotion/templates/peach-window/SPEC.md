# Template `peach-window` (Peach window light)
Reference reel: DdJiMetSQ1t (+ DcVR-59y5Ix navy variant in a phone frame). Family: calm-light. Energy: calm.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: warm, human, reflective; owner-approved 2026-12-11
- Best for: creator / mindset lessons, founder stories, soft explainers, anything emotional

## What the reel is (design notes written while building it)
> LOOK peach-window  <- DdJiMetSQ1t (+ DcVR-59y5Ix = same build recoloured navy in a phone frame). Owner-approved calm base (2026-12-11).
> Peach paper + blurred window-pane light + palm shadow; Marcellus serif (setup) + Marcellus caps terracotta (key); heroes on terracotta discs, cropped by the frame;
> calm dissolves (6 % drift) + 3 %/s push; hanging "?" pendulum, timeline bricks, self-drawing ring.

## World / ground
peach radial paper, blurred window panes + palm-leaf shadow drifting; heroes sit on terracotta discs cropped by the frame; hanging '?' pendulum, timeline bricks, self-drawing ring

## Palette
- paper `#F8E3D3`
- paper_edge `#DBB192`
- terracotta `#B0562C`
- disc `#EC9A5E`
- ink `#2B1B12`

## Type
- setup: Marcellus Regular 3-4 % h
- key: Marcellus caps terracotta 5-8 % h
- aside: Playfair Display Medium Italic

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: calm dissolve: 12 f fade + 6 % drift, cards overlap 14 f
- World push: 3 %/s world push
- Entries settle in 8 f, then keep drifting; an event every ~2 s (3.9 per 10 s); longest still 0.20 s
- Words / key: words blur-in as spoken, key blur-in
- Hero: full-colour cut-out on a terracotta disc (disc is OURS, never generated), contact shadow

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 window light already drifting, 0.3 setup words blur in, 0.8 hero lands on its disc (settle 8 f), 1.4 key word, 2.0 ring draws itself or pendulum swings in

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: pop x11, boom x2, tick x1; bed about -11 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Do not
rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
