# Asset-sheet prompt — Impossible Worlds

Generate only movable cutout assets. EffectCraft creates the final scene, typography, environment, camera and motion. A cell may contain a carefully grouped miniature diorama or character-object interaction when the whole group reads as one concept and can be removed as one silhouette.

## Master prompt

```
Create ONE high-resolution square asset sheet for a premium motion-graphics film.
Use a 2x2 grid for four complex miniature compositions, or a 2x3 grid only when all six concepts remain large and crisp. Choose the grid based on actual detail, not the desire to fit more objects.

BACKGROUND: perfectly flat, uniform chroma-key green #00B140 across the entire image. No gradient, texture, floor plane, room, landscape, cast shadow on green, reflection, vignette, border, grid line or label. No asset may contain this exact green.

ART DIRECTION: premium tactile miniature-world photography, warm ivory / cobalt / coral / restrained brushed brass, believable practical-set construction, precise scale detail, directional soft studio light, crisp silhouettes, rich material response, subtle microtexture. No generic stock-photo poses and no repeated black-suit characters.

CELL RULES:
- One independently removable visual concept per cell.
- A concept may be a single object OR a self-contained grouped composition: tiny people interacting with a giant object, miniature diorama on a compact plinth, forced perspective, surreal hybrid or architectural cutaway.
- Keep all interacting parts connected as one clear grouped silhouette. Do not separate parts that must move together.
- Keep 12–15% clear green gutter around the complete silhouette.
- Every object and person fully inside its cell, no cropping, no touching another cell.
- No text, typography, letters, numbers, logos, watermark or UI labels.
- Avoid tiny unreadable people; use clear body shapes, poses and visible interactions.
- No detached particles, smoke clouds or loose effects. No full-frame background plates.

ASSETS, left to right, top to bottom:
1. CLOCKMAKER WORLD: a tiny craftsperson repairing the exposed escapement of an enormous antique clock, oversized brass gears and one visible hand, compact ivory stone plinth, dramatic low three-quarter camera, clear single grouped silhouette.
2. PHONE CITY: a miniature crew climbing, opening and operating a monumental modern smartphone as if it were a skyscraper, one tiny worker on a ladder and one opening a glowing side panel, cobalt glass and brushed metal, three-quarter diagonal camera.
3. BRAIN ATLAS: a sculptural human brain opened as a miniature connected city, tiny roads and a few small operators integrated into the folds, ivory ceramic and cobalt inlays, elevated oblique camera, one dominant brain silhouette.
4. DOORWAY WORLD: a tiny founder-like figure opening a monumental architectural doorway, the door frame and figure form one grouped cutout, warm ivory stone with a restrained coral interior glow, low wide-angle perspective.
```

## Topic adaptation

Replace every numbered concept with an asset group derived from the actual script. Do not blindly reuse sample assets. Explore direct symbol, surreal metaphor and miniature interaction; choose the clearest idea. A grouped asset must still have one dominant focal point and one obvious action.

## Creator likeness

Use the owner's reference photo only when the creator's presence adds narrative value. State exactly which numbered cell uses the reference and preserve recognizable face, skin tone, hair and beard. Do not force the creator into every scene or turn him into a historical person.

## Resolution and split

- 2048 px: aim for 4 complex assets maximum.
- 4096 px: 4 complex assets or up to 6 moderate assets.
- If tiny interactions are not readable at final phone size, split into separate prompts.
- After generation, use split_sheet.py, inspect the index sheet and reject halos, green spill, clipped props, touching silhouettes or unreadable miniatures.
