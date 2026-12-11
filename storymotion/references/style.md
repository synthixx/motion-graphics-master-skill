# storymotion style reference (exact numbers)

Measured from the 9 references (`D:\VideoArchive\refs\storymotion\`, STUDY.md has per-reel breakdowns). Canvas
1080x1920, 30 fps. All px below are at 1080 wide (references were 360-1080 wide; scaled).

## Type
| role | face (kit const) | size | colour | motion |
|---|---|---|---|---|
| setup line | Marcellus (MARC) / Poppins 500 (POP) / Bodoni Moda italic (BOD) | 54-74 px (3.0-3.8 % of H) | look.ink | each word: opacity 0→1, blur 8→0, y +10→0 over 7 f, starting 4 f before it is spoken |
| KEY word | Marcellus caps / Poppins 800 / Oswald | 110-210 px (2-2.5x setup) | look.key / accent | blur 14→0, scale 1.18→1, tracking .14→.02 em, 13 f softLand, lands ~8 f before spoken |
| tiny line under hero | setup face | 50-56 px | ink | same as setup |
| one emotive word | Pinyon Script / Playfair italic | 76-90 px | accent | same as setup, no stroke |
| neon key (dark) | Poppins 800 | 170-200 px | #ff2a3d | flicker 12 f + glow 14/40 px |
Setup sits at y 200-470 (10-25 % of H), key directly under it (gap ≈ 0.1 x key size). Faux-bold stroke 1.2 px on
Marcellus setup (the reference serif is heavier than Marcellus regular).

## Heroes
- width 55-90 % of frame; centre y 1060-1460; drop shadow `0 22px 26px rgba(40,20,10,.35)`.
- pop: scale .7→1 + blur 12→0, 16 f softLand (+ small rotate -18°→0); idle bob ±6 px / 34 f period.
- tint (duotone): colour layer, mix-blend `color`, 70 %. Sticker: 5 px white outline. Halftone: grayscale + contrast
  1.3 + 7 px dot screen at 80 %.
- disc behind hero: 0.7-1.1 x width, bevel (inner light top, inner shade bottom, 26/50 px outer shadow), 16 f snapSettle.

## Motion
- Shot (owner-approved 2026-12-11, calm): enter 36 f softLand drift 8 % of the frame + 18 f fade + soft blur; exit drifts
  only 6 % (16 f softInOut) and fades in the last 12 f; cards overlap 14 f; push +8 % scale over the card.
  (The first proof used fast whips, 30/14 f from off-frame: the owner rejected them as too visible.)
- Motion curve DdJi (10 fps, 64 px): whips peak 15-37, holds 1-5, never 0 for more than 0.3 s.
- Gobo flowers spin 0.2-0.25°/f; chrome stars 1.2-1.5°/f; dashed rings 0.4°/f; window light drifts ±22 px.
- Arc device: circle r ≈ 1050 centred off-frame right (cx 1500, cy 960), 3 px ink stroke draws in 20 f; chips
  112 px (accent fill, 6 px white ring) + 46 px labels pop on their spoken word and ride the arc at 0.3°/f.
- Tracks device: rows of rounded bars (r 14, 100 px tall, 26 px gaps), enter rotate -14°, skewY 8° → flat in 16 f,
  rows drift ±18 px, playhead 4 px black + 32 px triangle.

## Looks (sm.tsx LOOKS)
peach (DdJi) · navy (DcVR) · cream (DXtv) · mono (DWbR/DRhM) · mint (DbYV light) · noir (Da6i / DbYV dark) · yellow (DXpQ).
Bar-check reference per look: peach/navy → DdJiMetSQ1t, mono → DRhMbt3icun, mint/noir → DbYVAiyphBu, cream → DXtv0xbEcFD,
yellow → DXpQrrFCP-6.

## Sound
Voice -14 LUFS integrated (platform level), music bed ≈ -24 dB under it (kit: 0.063 linear), quiet air sweep under every dissolve
(volume 0.12), soft pop on chips / icons. No SFX on every word.

## Proof (2026-12-11): DdJiMetSQ1t 0-8.2 s recreated with the kit
Project `rm/2026-12-storymotion-proof` (keyed to the reference's own word timing, own legal assets: Rijksmuseum compass
CC0, Rodin Thinker CC BY-SA 4.0, Pixabay bust, owner-pack brain). Board: `out/board_final.jpg`.

| iteration | change | cuts/10s (ref 0) | motion (ref 17.4) | fill (ref 45.1) | colourful (ref 55.9) | smooth_check |
|---|---|---|---|---|---|---|
| 1 | first build | 9.7 | 1.41 (0.08x) | 49.3 | 50.1 | FAIL (10 spikes) |
| 2 | push + full off-frame exits | 6.1 | 7.2 | 49.7 | 49.8 | PASS |
| 3 | overlap cards, picture leads voice | 1.2 | 10.2 | 48.2 | 48.8 | PASS |
| 4 | long whips (30/14 f), idle spin/drift | 0.0 | 14.9 (0.86x) | 47.2 (1.05x) | 47.6 (0.85x) | PASS |
| 5 | keys lead 8 f, earlier shot 2 | 0.0 | 14.6 (0.84x) | 48.2 (1.07x) | 48.8 (0.87x) | PASS (median change 3.5 vs ref 5.0) |
Honest gaps: the reference's heroes are AI-made, saturated orange images (curly-hair boy, statue-man); ours are tinted
real photos, so colourfulness stays ~13 % lower and the people look like statues. Type faces, sizes, positions,
palette, disc, bricks, word timing and whip timing match the board.

## Sample short (2026-12-11): "Quiet is where it's built", look mono + red, 16.4 s, 9 cards
`rm/2026-12-storymotion-sample`. smooth_check PASS (2 events = the planned hard cuts into/out of the noir card).
bar_check vs DRhMbt3icun: cuts/10s 3.69 vs 2.38 (ok), motion 9.8 vs 16.5 (LOW 0.59x), fill 52.8 vs 44.1 (ok),
colourful 34.4 vs 54.4 (0.63x). Gap: the mono look is grey by design and DRhM is a fast, cut-heavy reel; for a closer
match use more dark/red cards and shorter cards (≤ 1.6 s).
