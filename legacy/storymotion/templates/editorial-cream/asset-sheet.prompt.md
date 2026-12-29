# Asset-sheet prompt for `editorial-cream` (give the asset prompt and a creator-reference prompt when the owner's likeness is useful; he generates, I design everything else)
The generator makes movable cutout assets on flat chroma green; the cream poster, type, grid and motion are ours. A cell may be a single object or one self-contained grouped miniature/surreal concept, kept as one clean cutout. Full rules, sizing and the
likeness prompt: `../../references/asset-sheet.md`. Fill the braces from the visual plan. Choose grid and item count for the actual output resolution; one independent concept per cell, with 12–15% gutters.

## Prompt 1: asset sheet
```
Create ONE square image at the highest available resolution: an asset sheet of {N} independent visual concepts for a motion-graphics video,
arranged in a {GRID} grid chosen to keep each concept sharp. Each cell contains one independently removable concept, centred with 12–15% clear green gutter around its full silhouette. A concept may be a single object or a self-contained grouped composition with interacting characters/props, miniature diorama, forced perspective, giant-vs-tiny scale or surreal hybrid.
Background: one perfectly flat, uniform, solid chroma-key green #00B140 everywhere. No gradient, texture, floor, cast shadow, ground
reflection, cell border or vignette. No object may be green.
Style: premium photoreal studio product render, soft warm light, rich micro-detail, matte ceramic cream plastic, brushed metal, kraft and cream paper,
glossy chrome; palette cream, warm grey, brushed steel, one orange accent. Every concept complete and inside its cell. Parts within one concept may interact or touch; separate cells must not touch or overlap.
Crisp clean edges, sharp focus, one soft key light from the upper left, the same on every object. No text, letters, numbers, logos or watermark.
Visual concepts, left to right, top to bottom:
1. {hero of card 0, object + material + angle}  2. {proof / second object}  3. ...  9. {spare}
```
## Prompt 2: likeness (owner attaches his own photo; optional; see asset-sheet.md for the template and the real-person rule)
After the sheet comes back: `split_sheet.py` (colour-key the green, 1-px alpha erode + green despill) -> `ec/assets/*.png` -> look at `index.jpg`
(whole items, no halo, right names) before building. Do NOT put the owner's cream flower on the sheet: he supplies it separately (cream flower, transparent).
