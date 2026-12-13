# Template `lilac-before-after` (Lilac before / after frame)
Reference reel: DfjAVFjKMhj (before / after, 15 s). Family: calm-light. Energy: medium.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: soft, tech-product, transformation; a fixed layout for the whole film
- Best for: before/after, transformation, 'raw to result', glow-up, tool or editing demos

## What the reel is (design notes written while building it)
> LOOK lilac-before-after  <- DfjAVFjKMhj (before/after frame, 14.8 s). A fixed layout for the whole film: lilac ground #EFEAF9, two big glossy purple 3D blobs cropped at the top-left and bottom-right
> corners (slow drift / rotate, the only texture); a small white "before" card (left, ~28 % wide) that shows only an audio waveform bouncing with the voice + player controls (= raw voice), a bigger "after" card
> (right, ~52 % wide) that overlaps it; both white, 6 px corners, soft shadow (blur 30, 20 %, 10 px down). Inside the after card: glossy purple 3D-render hero + small floating spheres, tiny 500 connector words
> above + ONE accent word in bold purple sans or italic serif, thin purple hairline arcs, the camera moves INSIDE the card (it never holds still). Cards are precomps the size of the card (they clip the content).

## World / ground
lilac ground; two big glossy purple 3D blobs cropped at opposite corners (slow drift / rotate); small white 'before' card (audio waveform bouncing with the voice + player bar) and a bigger white 'after' card (precomp the size of the card, content camera moves INSIDE)

## Palette
- lilac `#EFEAF9`
- purple `#7B3FF2`
- purple_light `#B58CFF`
- purple_dark `#2A0F5C`
- card `#FFFFFF`

## Type
- setup: Poppins Medium tiny connector 2.8 % h
- key: ONE accent word bold purple sans OR italic serif

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: inside the card: dissolve + 3 % push; the frame itself never changes
- World push: content moves inside the card
- Entries settle in 8 f, then keep drifting; an event every ~2 s (6.1 per 10 s); longest still 0.13 s
- Words / key: connector words fade, accent word blur-in
- Hero: duotone purple render hero + 2-3 floating spheres inside the card; the 'before' side is only a waveform

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 frame + blobs already moving, waveform bouncing, 0.3 setup, 0.8 hero in the card, 1.4 accent word, 2.0 hairline arc + spheres

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: pop x2, tick x1 (very quiet); bed about -14 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Do not
rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
