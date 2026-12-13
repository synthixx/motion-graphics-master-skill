# Asset-sheet prompt for `studio-white` (give BOTH prompts to the owner; he generates, we design everything else)
The generator makes ONLY isolated objects on flat chroma green. Rules, sizing and the likeness prompt: `../../references/asset-sheet.md`. <= 9 objects, 3x3, one hero per cell, 15 % gutters.

```
Create ONE square image (largest size you can output, ideally 4096x4096): an asset sheet of {N} separate objects for a motion-graphics video,
arranged in a neat 3x3 grid, each centred in its own cell with at least 15% empty space around it.
Background: one perfectly flat, uniform, solid chroma-key green #00B140 everywhere. No gradient, texture, floor, cast shadow, ground
reflection, cell border or vignette. No object may be green.
Style: clean glossy 3D icon-style objects, white-friendly, soft studio light, one green-tinted accent allowed only if it is NOT chroma green (use deep emerald #0E7A4A); no object may be bright green #00B140.
Every object complete, inside its cell, nothing cropped or touching. Crisp clean edges, sharp focus, the same single key light on every object.
No text, letters, numbers, logos or watermark.
Objects, left to right, top to bottom:
1. {hero of card 0}  2. {hero of card 1}  3. ...  9. {spare}
```
Likeness prompt (optional, owner attaches his own photo): see `asset-sheet.md`.
After the sheet comes back: `split_sheet.py` -> `assets/*.png` -> look at `index.jpg` (whole items, no halo, right names) before building.
