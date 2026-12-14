# Template `gallery-spotlight` (Gallery spotlight)
Original design (2026-12-14, owner asked for a premium / clean / professional template; no reference reel). Family: showcase. Energy: calm.
Built in EffectCraft 0.26 (software renderer) with `../../kit/ec_core.jsx`; proof stills: `proof.png` (4 sample cards of the First Email script). Code: `look.jsx` (`step(0)` = ground, `step(1..4)` = sample cards).

## Feel and when to use it
- Mood: a museum at night, one exhibit at a time. Quiet confidence, expensive, nothing shouts. The object is the star, the type is engraved.
- Best for: invention / history / "first of its kind" stories, product and object stories, brand origin films, anything where each card is ONE strong physical object.
- Not for: lists with 8 tiny icons, hype / meme topics, anything needing speed (use lime-cut / hype-mint-black).

## World (what is on screen, back to front)
1. Vertical ramp `#0C0B0A -> #221E1B` (stage ambient).
2. Stage floor from y 1290 (`#26221F`, 72 %) + ivory hairline horizon at y 1290 (18 %).
3. Inset frame: ivory 1.5 px rect at (44, 44, 992, 1832), 16 % (the "picture frame" that makes it feel like a gallery print).
4. ONE spotlight cone: warm rect 940 x 2500, 9 % opacity, blur 170, hangs from the top edge, rotates about its top and swings 6-7 degrees to aim at each new object (`ANG[card]`).
5. Per object: contact shadow ellipse + warm light pool on the floor + a small PLINTH (lighter top face, dark front, 2 px brass edge) built inside the object's group; the object stands on the plinth top (base line y 1320 + 26).
6. Card content (type, object, brass hairline, placard) - see below.
7. "blackout dips" layer (card change) and a FINISH adjustment layer: grain 0.4 monochrome + vignette 40.

No rings, no stars, no particles, no confetti. The only accent is brass; use it for hairlines, the placard number and the link pulse.

## Palette
- ink `#0E0D0C`, floor `#26221F`, plinth `#2B2724` (top `#463F38`)
- ivory `#F2EDE3` (type, frame, 18 % hairlines)
- brass `#C8A15A` (ONE accent: rules, placard number, pulse)
- warm light `#FFE3B8` (spot cone and light pools only)

## Type
- setup: Playfair Display Medium Italic 50 px, ivory, words 30 % -> 100 % as spoken (`line(..., {ghost:true})`)
- key: Marcellus Regular caps, tracking 8, `fit()` to 800-900 px wide, cap 96-190 px. Reveals alternate: `blur`, `slide` (from the side the card's text column sits on), `pull`.
- label (placard): JetBrains Mono 32 px `No. 0X` in brass + 30 px name in ivory 80 %, tracking 3-4, left aligned at x 90, y 1404-1510 (above the bottom 380 px zone where platform UI sits)
- a ghost numeral / year (Marcellus ~330 px, ivory 7 %) may sit BEHIND the object on a number card

## Card layouts (rotate them; the same layout never twice in a row)
| layout | where the type goes | hero entry |
|---|---|---|
| A centred | setup y 250, key 2 lines from y 330 (spacing size x 1.12), 180 px brass hairline under the key | rises from below (dy +420, spin -40) |
| B left column | x 100 left aligned, setup 2 lines y 250/310, key from y 400, ghost numeral behind the object | slides in from the left (dx -520, spin 45) |
| C key behind | setup y 250/310, huge key (cap 190) from y 400 sitting BEHIND the object top edge; legibility check: no letter more than 25 % covered | drops from above (dy -640, `bounce` squash on landing) |
| D pair | key y 330 (cap 130), setup y 500, small tracked key (96 px, tracking 14) y 560 with a brass hairline | two objects from opposite sides (dx -480 / +480); brass link line + one travelling dot at the spoken verb |

## Motion
- Entries settle in 16-18 f (calm), objects are ALIVE: every hero is a `group()` (3D swing-in then continuous Y/X/Z sway + float, whole cycles per film) - never pop-then-bob.
- World push 1.0 %/s per card.
- Card change = lights dim: `blackout dips` 0 -> 92 % -> 0 over [S-6 .. S+16], peak at S+5 (the old card has fully faded by S+12, so the swap is never seen); the cone swings to the next object during the dip. Use `kfm()` for keys on MAIN layers (global frames).
- Each card must differ: entry side, spin, layout, key reveal (rule from grey-gobo variety).

## Hook (first 3 s; gate = stills at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s)
0.0 empty stage (frame, floor, soft light already there), 0.1 setup words ghost in, 0.4 object rises into the light, 0.9 placard draws in, 1.4 key words blur in on the voice, 2.6 brass hairline under the key.

## Sound
Budget ~8 SFX per 30 s, never two within 24 f (`sfx()` enforces it): one lock/click on the hook, one soft low pop on a landing, one tiny key click on a link pulse. SFX levels -10 to -13 dB (audible, never below -14; owner 2026-12-14). Bed -25 dB under the voice, master -14 LUFS (`scripts/loudness_stereo.py`). Voice untouched (am_liam 1.0).

## Build
`kit/build_look.sh <project> gallery-spotlight <cards>` with `build/words.js` + `build/look.jsx` + cut-outs in `assets/`. Replace the `setupL(...)` strings, the `gkey(...)` words, the file names and `placard(...)` texts per film; keep `ANG[]` one entry per card (angle = -atan(dx / 1440) in degrees for the object x offset dx from centre). The look expects the project to be open in the GUI (`--control 9877`) and refuses a wrong project (guard in `build_look.sh`).

## Do not
rings or stars, a second accent colour, more than ONE huge key per card, key text covered more than 25 % by the object, placards bigger than 32 px or lower than y 1520, hard cuts or fast whips, full-frame photos, a CTA ending, voice effects, objects that do not touch a plinth, the same entry side twice in a row.
