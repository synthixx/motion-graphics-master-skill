# T3 exact recreation (DXtv cards 1-3, learning build, 2026-12-11): measured numbers
Project: `rm/2026-12-storymotion-learn-dxtv` (private, learning only; the reference's own audio/words drive timing; heroes = the owner's AI sheet).
Canvas 1080x1920 = reference 360x640 x3. All px below are canvas px.

## Cuts and rhythm (from `ref_trace.py cuts`)
- Hard cuts at ref frames 53, 125, 172 (1.77 s, 4.17 s, 5.73 s): card lengths 53 / 72 / 47 f. One `Hit` (airy sweep 0.2) 2 f before each cut.
- Around every cut the frame diff ramps 12 -> 24 for ~4 f BEFORE it (hero sliding out) and decays 25 -> 12 over ~8 f AFTER it (next hero settling): that is the "alive" feel of a hard cut. Never cut on a still frame.

## Hero motion (kit `Hero` in sm2.tsx, fits the reference within 5 px of 640)
- Arrival: near-instant (first 4 f cover ~75 % of the distance, from below), then exponential settle, tau 7.5 f (king), 9 f (editor, slides 54 px from the right + scale 1.06 -> 1), 6.5 f (spartan, slides 210 px from the right).
- Hold: drift 1.3 px/f (editor), push +0.14 %/f (spartan), king still.
- Exit: ease-in slide of 48-110 px to the left over the last 7 f before the cut.
- Heroes are big: ~0.85-1.0 x frame width, bottom cropped by the frame, lower 60 % of the canvas. king top y 612-657, editor top 740-756, spartan top 330-348.

## Type (px)
| element | font | size | position |
|---|---|---|---|
| setup line | Montserrat 500, lowercase, ls -0.01em | 45 (card 1) / 64 (card 2) | centred, y 374 / 310; words fade in from blur 7 px over 8 f on their spoken frame |
| KEY | Montserrat 800, orange #ee5a14 (gradient in the ref), 30 letters/s (1 per frame) | 112 / 120 / 96 | centred, y 408 / 362 / 1335 |
| small aside | Kalam 400 | 40 (is), 58 (everything feels) | right of the key / y 1280, x centre 623 |
| body copy | Montserrat 500, grey #5a4a40, ls -0.02em, lh 1.5 | 26 (hidden behind hero) / 34 (bottom, 3 lines) | y 1685 |
| barcode | 298 x 126 | | x 369, y 133, blurred 0.9 px/f for the first 10 f |
| selection box | dashed 3 px, 28 px squares, from f 3 to the cut | | x 138-895, y 858-1433 |
| micro label | "4K ULTRA HD" badge + "QUALITY CONTENT IS NOT ALWAYS IN 4K", right "feather frames (by marvix.motion)" | 24 | y 60-130 |
Montserrat + Kalam are in assets/fonts (SIL OFL).

## Ground
Warm cream radial #fdecd8 centre -> #f8e0c6 edge. A white blurred cloud ellipse (1320x300, blur 22) behind the spartan's waist replaces the AI-cloud base.

## What the AI sheet gave (and did not)
Heroes from the owner's 6-item sheet fit the reference geometry well; at a 1254 px sheet each item is only 360-570 px, so a hero shown at 900 px is soft: ask the generator for 4096 px. The king/editor/spartan had faces and different poses than the reference: placement was fitted by height + bottom edge, not by pixels.
