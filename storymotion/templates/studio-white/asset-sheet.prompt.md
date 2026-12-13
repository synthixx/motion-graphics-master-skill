# Asset-sheet prompt for `studio-white` (give the asset prompt and a creator-reference prompt when the owner's likeness is useful; he generates, we design everything else)
The generator makes movable cutout assets on flat chroma green. A cell may contain one object OR one self-contained grouped concept (character interaction, miniature diorama, giant-vs-tiny scale, forced perspective or surreal hybrid). The complete group must remain one independently removable cutout; no full-frame scene plate. Rules, sizing and the likeness prompt: `../../references/asset-sheet.md`. Use the highest practical resolution; choose the grid and item count to keep each asset sharp. One independent visual concept per cell; grouped miniature/surreal compositions are allowed. Keep 12–15% gutters.

```
Create ONE square image at the highest available resolution: an asset sheet of {N} independent visual concepts for a motion-graphics video,
arranged in a {GRID} grid chosen to keep each concept sharp. Each cell contains one independently removable concept, centred with 12–15% clear green gutter around its full silhouette. A concept may be a single object or a self-contained grouped composition with interacting characters/props, miniature diorama, forced perspective, giant-vs-tiny scale or surreal hybrid.
Background: one perfectly flat, uniform, solid chroma-key green #00B140 everywhere. No gradient, texture, floor, cast shadow, ground
reflection, cell border or vignette. No object may be green.
Style: clean glossy 3D icon-style objects, white-friendly, soft studio light, one green-tinted accent allowed only if it is NOT chroma green (use deep emerald #0E7A4A); no object may be bright green #00B140.
Every concept complete and fully inside its cell. Parts within one concept may interact or touch when they form one grouped silhouette; separate cells must never touch or overlap. Crisp cutout edges, sharp focus, coherent lighting and enough detail for the final display size.
No text, letters, numbers, logos or watermark.
Visual concepts, left to right, top to bottom:
1. {hero of card 0}  2. {hero of card 1}  3. ...  9. {spare}
```
Creator-reference prompt (include only when the owner's likeness helps the script; owner attaches his own photo): see `asset-sheet.md`.
After the sheet comes back: `split_sheet.py` -> `assets/*.png` -> look at `index.jpg` (whole items, no halo, right names) before building.
