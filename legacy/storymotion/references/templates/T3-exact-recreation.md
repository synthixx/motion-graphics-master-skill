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

## Hand-off between cards (measured at all 7 cuts, hero centroid/area over 9 f before and 12 f after each cut; owner asked "how does it enter, leave, and the next one come")
The outgoing hero never just vanishes and the next one never just appears: they travel the SAME direction (a conveyor), so the cut reads as one continuous motion.
| cut | outgoing hero (last 9 f) | incoming hero (first 12 f) |
|---|---|---|
| 1 king → editor | slides LEFT 15 px of 360 (4 %), accelerating | enters from the RIGHT, 61 px (17 %) travel, decelerating, area 875→812 (scales down 7 %) |
| 2 editor → spartan | slides LEFT 14 px | enters from the RIGHT, 60 px travel, scale 0.95→1.05 grows into place |
| 3 spartan → phone card | RISES 17 px and shrinks 8 % | enters from BELOW, 73 px travel, no sideways move |
| 5 phone card → note | zoom-out shrink 4 % | note arrives 8 % LARGE and scales down into place |
| 6 note → big card | drifts RIGHT 19 px | enters from BELOW, 10 px rise |
| 7 big card → dark CTA | holds still | dark card is static, long rise sound instead |
Numbers (canvas x3): exit travel 45-110 px over 7-9 f (ease-in, quadratic); entry travel 180-220 px sideways or ~220 px from below over ~12 f to 90 % (exp settle tau 5-8 f). Pair them: exit LEFT → enter from RIGHT; exit UP → enter from BELOW. Kit: `Hero` (`from`, `exit`, `exitAt`).

## Sound (measured on the reference audio, voice RMS -13.6 dBFS)
- One whoosh/hit per transition, **3-8 f BEFORE the cut** (not on it): at 1.61 s (cut 1.77), 5.59 s (cut 5.73), 9.31 s, 11.68 s, 13.62 s; a mid-card turn sound at 7.47 s; the long 515 ms rise at 16.20 s before the CTA card. None at the cut that falls inside a spoken word.
- Length 75-215 ms (2-6 f); a 515 ms rise only before the ending. Level: RMS **-8 to -16 dB below the voice (median -12 dB)**, peak -6 to -15 dBFS; broadband (0.4-9 kHz), no tonal bed.
- The sounds sit in the voice GAPS: the mix is gated (digital silence ~ -118 dB between words), hits are not allowed to collide with words.
- Typing: high band (3-9 kHz) is +4.6 dB above the voice's own high band while typing (-22.4 vs -27.0 dB), so ticks are audible but small; ~30 ticks/s.
- Music bed: ~ -23 dB RMS in the gaps (about -10 dB under the voice); our `musicBed` -24 dB is in range. Kit defaults: `Hit` v 0.2 (≈ -12 dB re voice after loudnorm), TypedKey vol 0.22, at `c - 5`, len 6.

## Card 2 timeline = code now
The coloured bars under the editor in the reference are AI paint. Kit `TimelineBars` (sm2.tsx) builds a moving motion-graphic timeline in code: 5 perspective-tilted tracks (yellow/cyan/yellow/teal/blue rounded clips, 1.3 px/f scroll, rows at different speeds), purple/pink markers bobbing above the top track, slides in from the left with the hero (exp settle tau 8). Place x -60, y 1530, w 1000 so it overlaps the hero's lower-left like the reference.
