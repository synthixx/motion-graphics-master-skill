# Template `raw-vs-edit` (Raw vs edit (presentation frame))
Reference reel: DXpQrrFCP-6 (raw vs my edit, 11 s). Family: showcase. Energy: high.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the same four-line script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: showcase / portfolio; the smallest and fastest events (4 f settle)
- Best for: editing-service and design-service reels, portfolio showcases, before / after pitches

## What the reel is (design notes written while building it)
> LOOK raw-vs-edit  <- DXpQrrFCP-6 (raw vs my edit, 10.9 s: the editing-service showcase). A PRESENTATION frame: light grey page #E3E3E3, a small white "Raw" card with a mic icon on the left and a big white 9:16 "My Edit" card
> (radius 4, soft shadow) on the right; handle in script at the bottom. Inside the big card, flat YELLOW (#F3C623) / white fields that WIPE (half-yellow panel slides in, full yellow flash for a one-word beat), diagonal soft window-light shadow,
> B&W (grayscale) cut-outs, heavy rounded grotesk (Poppins ExtraBold, dark brown) + a tiny italic connector ("no", "but with") on the key word's shoulder, and an ending bar chart "Real" (black) vs "Growth" (yellow) growing from the floor.
> Card contents are a precomp the size of the card (clips everything); hard cuts inside the card.

## World / ground
light-grey page; small white 'Raw' card with a mic icon on the left, a big white 9:16 'My Edit' card (radius 4, soft shadow) on the right; inside it flat yellow / white fields that WIPE, diagonal window-light shadow, B&W cut-outs, final bar chart 'Real' (black) vs 'Growth' (yellow) growing from the floor

## Palette
- page `#E3E3E3`
- yellow `#F3C623`
- brown `#2B1B10`
- white `#FFFFFF`
- black `#000000`

## Type
- key: Poppins ExtraBold dark brown (heavy rounded grotesk)
- connector: Playfair Display Medium Italic tiny ('no', 'but with') on the key's shoulder
- handle: Pinyon Script at the bottom

## Motion + cuts (measured on the reference, `D:\VideoArchive\refs\storymotion\DNA.md`)
- Between cards: hard cuts inside the card (4 f settle), full yellow flash for one-word beats
- World push: none (frame is fixed; content moves)
- Entries settle in 4 f, then keep drifting; an event every ~2 s (8.2 per 10 s); longest still 0.60 s
- Words / key: key blur-in / pop, connector fades
- Hero: greyscale (halftone-style) cut-out in the big card; yellow disc behind it on some cards

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 frame + mic card visible, 0.2 yellow half-panel slides in, 0.5 hero, 0.9 key, 1.3 flash cut, 2.0 next card

## Sound
One soft sound per ARRIVING element (1-2 f before it), none on exits. Reference mix: pop x4; bed about -10 dB under the voice; master -14 LUFS (stereo, `scripts/loudness_stereo.py`). Voice stays untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> <this id>`: concatenates `words.js` + `kit/ec_core.jsx` + `look.jsx`, runs `step(0..N)`. Replace `SET` / `KEYW` (and `files`) with the film's lines and cut-outs, set `NSC`, `S`, `TOTAL` from `words.json`. Then run `rebuild_live.sh`-style per-card builds and look at the stills before opening the project.

## Do not
rings behind every object (unless this look's world has them), tiny stars / sparkles, voice effects, 16-f entries, a card with nothing moving, a CTA ending (like / share / follow), a look change mid-film.
