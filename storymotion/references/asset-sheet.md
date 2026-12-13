# Asset sheet: the AI makes ONLY isolated assets on flat green; we design the poster ourselves

**Rule (owner 2026-12-13, after a rejected attempt):** the image generator never makes a designed scene, poster, plate, layout or text.
It makes separate objects (and the owner's likeness) on a flat chroma-green background. The scene, type, grid, colour, light, camera and
motion are designed by us in EffectCraft (look = the template picked by the rotation rule in `../templates/INDEX.md`; there is no default look). If a prompt describes a place, a desk with
things on it, a finished frame or a storyboard, it is wrong: split it into single objects.

## Every topic ends with TWO prompts (deliver them together with the script, then STOP)
| prompt | what it is | when |
|---|---|---|
| **1. Asset sheet** | ONE image, a grid of <= 9 separate objects (heroes of the plan + 1-2 spares), flat green | always |
| **2. Likeness** | the owner's attached photo as the character, one pose per line, flat green | always give it; the owner uses it only if a scene needs a person. Real historical people told as fact (Tomlinson, Edison, Otis): plan the scene without a face, the likeness is only for an invented role (founder, king, worker) or when the owner asks |

Also give: title, on-screen caption lines, hashtags. The owner generates both images
(ChatGPT image / Gemini / Ideogram; the 4 GB GPU here cannot), drops them in `projects/<slug>/sheet/`, and says "ready".
While he does that, run the voice in the background. If he says "skip", fall back to references/assets.md (owner pack → stock).

## Build prompt 1 from the plan
1. The plan's "hero" column is the shopping list. As many items as the script really uses, never padding. **Ask / know the generator's
   maximum output size first**: item size = sheet size / grid; the item must be >= display size / 1.3. 1024 px sheet → <= 4 items;
   2048 px → 6-9 items; a 4096 px sheet → 9+. Too many items = soft cut-outs (a 1254 px sheet of 6 gave 360-570 px items). When in doubt make
   sheet 2 instead of shrinking items. Wide gutters (>= 15 % of a cell): two touching items merge into one cut-out.
2. A hero is a SYMBOL of the line (a sealed envelope = a secret), never a literal busy scene. Props that make the story (post-its, cable,
   key) are their own items, not painted around the hero. An object used twice in the plan is listed once.
3. Describe each item as **object + material + angle (+ the one light cue)**: "vintage brass alarm clock, 3/4 front view". One hero per cell,
   sharp clean edges, complete, nothing cropped, no text/letters/logos on it (type is ours).
4. Premium wording (Pinterest research, `design-research.md`): material names (brushed metal, matte ceramic cream plastic, glossy chrome,
   frosted glass, kraft paper), one soft key light from the upper left, "crisp edges, high-end product render, sharp focus". Use the
   look's palette so cut-outs sit on cream without a clash.
5. Save as `projects/<slug>/sheet/prompt.md`, show it to the owner in a code block.

## Prompt 1 template (fill the <...>; keep every "no ..." line, they make the cut clean)
```
Create ONE square image (the largest size you can output, ideally 4096x4096): an asset sheet of <N> separate objects for a motion-graphics
video, arranged in a neat <3x3> grid. Each object is centred in its own cell with at least 15% empty space around it.

Background: one perfectly flat, uniform, solid chroma-key green #00B140 everywhere. No gradient, no texture, no floor, no cast shadows
on the ground, no reflections on the ground, no cell borders, no vignette. No object may be green.

Style: <style line>. Each object is complete, fully inside its cell, nothing cropped, nothing touching or overlapping another object.
Crisp clean edges, sharp focus, one soft key light from the upper left, the same light on every object. No text, no letters, no numbers,
no logos, no watermark on or around the objects.

Objects, left to right, top to bottom:
1. <object + material + angle>
2. ...
```
Background colour: green #00B140 is the default. Use magenta #FF00FF only when an item is green. Never a colour that appears in the item.
Style line per look (the per-template line is in `templates/<id>/asset-sheet.prompt.md`): cream / peach / yellow = `premium photoreal studio product render, soft warm light, rich micro-detail`;
navy / mint = `clean photoreal studio render, cool soft light, crisp edges`; mono / noir = `high-contrast black-and-white photoreal, film grain`;
statues = `classical white marble sculpture, museum light, sharp chisel detail`; chrome = `liquid chrome and glossy ceramic 3D render, sharp edges`.

## Prompt 2 template: owner likeness (he attaches his own photo in the generator)
```
Use the person in the attached photo as the character. Keep his face, skin tone, hair and beard exactly the same (same identity in every pose).
Create ONE image with <2-4> separate full-height poses of him, side by side with wide gaps, each fully inside its cell:
1. <role + clothes + props, e.g. a 1970s engineer in a white shirt and tie>, <pose>, 3/4 view
2. ...
Background: one perfectly flat solid chroma-key green #00B140, no floor, no shadow on the ground, no gradient. Studio light from the
upper left, sharp focus, photoreal. Nothing green on the clothes. No text, no logos, no watermark, nothing cropped.
```
One pose per line. Mark AI scenes with a realistic person in the YouTube description (AI disclosure).

## Then cut it
```
python .claude/skills/storymotion/scripts/split_sheet.py projects/<slug>/sheet/<image> <out dir> \
  --names clock,eye,phone-hand,...      # in the prompt's item order; omit to get 01.png, 02.png ...
```
It reads the background colour at the border, splits the items, cuts each (`--key` = colour key only, faster, for hard-edged objects),
trims, caps at 1200 px, and writes `index.jpg` (numbered contact sheet). Look at index.jpg: every item whole, no green halo, order matches
the names. A merged pair → `--gap` smaller; a split item → `--gap` larger; still wrong → ask the owner to regenerate just that item.
For EffectCraft builds the cut-outs go in `projects/<slug>/ec/assets/`; a 1.2-1.5x upscale (`ec.distort.upscale`) is fine on smooth
objects, never more.

## Legal + disclosure
AI images from the owner's own generator account are his to use (check that generator's terms for commercial use).
Log each as `"source": "AI asset sheet (<generator>)"` in credits.json. Realistic people or scenes → tick YouTube's AI disclosure in
publish.md. Never prompt for real people, brands or logos.

## Wording that worked (owner's sheet, 2026-12-11, T3 recreation)
`cinematic hyper-detailed 3D character render, black chrome and dark charcoal materials with ONE copper-orange accent, dramatic soft rim light, sharp edges, photoreal micro-detail` + per item `<subject> in strict side profile / front three-quarter, waist-up, cut off cleanly at the chest`. Result: crowned king, TV-head editor, Spartan, gold music note, masked suit, blindfolded marble bust, all usable.
