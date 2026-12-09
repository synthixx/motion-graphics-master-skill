# Taste: why a frame looks "AI-generated", and what a designer does instead

Read at step 3 (Look) and again at step 8 (QA). A viewer who has seen a thousand AI promos spots the tell in one frame.
The tell is not the motion. It's the colour, the light and the type.

## The tells → the fix
| AI tell | Why it reads as AI | Do instead |
|---|---|---|
| Electric blue + cyan, or purple → pink gradient | default of every generator and template | palettes from print, film, signage: ink black, warm off-white, newsprint, one signal colour (vermilion, mustard, racing green, cobalt) |
| Big radial glow behind everything (bright centre, dark corners) | "spotlight on void" — no real room looks like that | a nearly flat ground (bg2 within ~3 % lightness of bg) + grain/paper texture; light comes from ONE side |
| Neon glow / bloom on text, lines, dots | light without a source | glow only on things that ARE light (a screen, a lamp, a laser line), max one per frame |
| Pure white text on pure black, or saturated colours everywhere | screen defaults | warm white ink (#ece8e1-ish), tinted blacks, ONE saturated accent, the rest neutral |
| Two accents fighting (blue + pink, cyan + magenta) | complementary neon = gaming/AI | accent2 is a quiet relative (mustard next to vermilion, ink next to cobalt), used for ≤ 10 % |
| Everything centred, same size, glassmorphism cards | template layout | type contrast (huge word + small label), left alignment, a grid, real edges and hairlines |
| Blobby mesh gradient moving in the background | the 2023 "AI startup" look | a still or slow ground: paper, film grain, a real photo, one soft light that drifts ≤ 3 % |

## Rules for the kit
- `LOOKS` are tuned to these rules (grounded palettes, low-contrast grounds, neutral glow). Change hues per video, keep the rules.
- `ShaderField`: background only, low contrast (pass shaded/near-bg colours); never as the hero.
- One light source per scene: `LightSweep` or a glow on the hero, not both on everything.
- Before QA: look at the middle frame in greyscale. If the only thing that makes it interesting is colour/glow, the design is weak.

## Quick check (step 8)
- [ ] no blue-cyan or purple-pink gradient grounds; ground contrast is low
- [ ] glow only on light sources, ≤ 1 per frame
- [ ] ink is warm/tinted, one saturated accent
- [ ] the frame still reads in greyscale (type contrast + layout carry it)
