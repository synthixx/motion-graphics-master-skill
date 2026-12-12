# Asset sheet: one AI image holds every hero of the film, then split_sheet.py cuts them out

Use it for EVERY film (own script or the owner's): write the prompt right after the plan, because the plan's
"hero" column is the shopping list. The owner pastes the prompt into an image generator (ChatGPT image, Gemini,
Ideogram...; the 4 GB GPU here cannot generate) and drops the result into `projects/<slug>/sheet/`.
While he does that, run the voice in the background. If he says "skip", fall back to references/assets.md
(owner pack → stock).

## Build the prompt from the plan
1. List every hero the plan needs, as many as the script really uses (owner 2026-12-11: no padding, and 9+ per sheet is fine IF the generator gives 4096 px: each item must still get ≥ 700 px, else split into sheet 2, 3; a 1254 px sheet of 6 gave 360-570 px items, soft when shown big). Leave wide gutters: two items that touch merge into one cut-out (spartan + bust did) and must be cropped by hand. Ask the generator for 4096 px / highest resolution:
   a 1254 px sheet of 9 items gave 140-390 px heroes (soft when shown at 600-1000 px). Add 1-2 spares the story might use (a chrome star,
   a second pose). An object used twice in the plan is listed once.
2. Describe each item as **object + material + angle**, never a scene: "vintage brass alarm clock, 3/4 front view".
   Characters: describe the person ONCE in a "Character" line and list only poses after it, so every pose is the same
   person (age, build, hair, clothes, colours).
3. Pick the style line from the look (below). Natural colour is safest: the kit tints / halftones later.
4. Save the prompt as `projects/<slug>/sheet/prompt.md` and show it to the owner in a code block.

## Prompt template (fill the <...>; keep every "no ..." line, they make the split clean)
```
Create ONE square image (2048x2048): an asset sheet of <N> separate items for a motion-graphics video,
arranged in a neat <3x2> grid, each item centred in its own cell with lots of empty space around it.

Background: one flat, uniform, solid <light grey #E8E8E8> colour everywhere. No gradient, no texture, no floor,
no drop shadows, no reflections, no cell borders.

Style: <style line>. Every item complete and fully inside its cell, nothing cropped, nothing touching or
overlapping another item. No text, no letters, no numbers, no logos, no watermark.

Character (same person in every pose): <age, build, hair, skin, clothes + colours>.

Items, left to right, top to bottom:
1. <object + material + angle>
2. ...
```
Background colour: light grey by default; green #00B140 when items are white or grey (marble, eyeball, paper);
magenta #FF00FF when items are green. Never white behind white objects.

## Style lines per look
| look | style line |
|---|---|
| peach / cream / yellow | premium photoreal studio product shot, soft warm key light, rich detail, editorial collage cut-out feel |
| navy / mint | clean photoreal studio shot, cool soft light, crisp edges, high-end magazine cut-out |
| mono / noir | dramatic black-and-white photoreal, high contrast, film grain, classical sculpture and vintage objects |
| statues / busts | classical white marble (or bronze) sculpture, museum lighting, sharp chisel detail |
| surreal collage | surreal editorial collage (e.g. a man in a suit with a vintage TV for a head), photoreal parts, clean seams |

## Then cut it
```
python .claude/skills/storymotion/scripts/split_sheet.py projects/<slug>/sheet/<image> rm/<slug>/public/img \
  --names clock,eye,phone-hand,...      # in the prompt's item order; omit to get 01.png, 02.png ...
```
It reads the background colour at the border, splits the items, cuts each with rembg (`--key` = colour key only,
faster, for hard-edged objects), trims, caps at 1200 px, and writes `index.jpg` (numbered contact sheet). Look at
index.jpg: every item whole, no halo, order matches the names. A merged pair → `--gap` smaller; a split item →
`--gap` larger; still wrong → ask the owner to regenerate just that item.

## Legal + disclosure
AI images from the owner's own generator account are his to use (check that generator's terms for commercial use).
Log each as `"source": "AI asset sheet (<generator>)"` in credits.json. Realistic people or scenes → tick YouTube's
AI disclosure in publish.md. Never prompt for real people, brands or logos.


## Premium wording that worked (owner's sheet, 2026-12-11, T3 recreation)
`cinematic hyper-detailed 3D character render, black chrome and dark charcoal materials with ONE copper-orange accent, dramatic soft rim light, sharp edges, photoreal micro-detail` + per item `<subject> in strict side profile / front three-quarter, waist-up, cut off cleanly at the chest`. Result: crowned king, TV-head editor, Spartan, gold music note, masked suit, blindfolded marble bust, all usable.

## Owner likeness + full scenes (owner 2026-12-12)
- **People scenes use the owner's face.** Whenever a card needs a person (king with a crown, founder, inventor, worker...), give a SECOND prompt next to the asset-sheet prompt: the owner attaches his own photo in the image generator (ChatGPT image / Gemini accept a reference photo) and the prompt says:
  `Use the person in the attached photo as the character. Keep his face, skin tone, hair and beard exactly the same (same identity). Show him as <role + clothes + props, e.g. a medieval king wearing a gold jewelled crown and a red velvet robe>, <pose>, 3/4 view, full body/waist-up, isolated on a flat solid green #00B140 background, studio light, no text.` One pose per line; same identity in every pose.
  Not for real historical people presented as fact (Otis, Edison): there the owner plays the role only if he asks; mark AI scenes in the description.
- **Whole scenes, not only objects:** the generator can also make an empty 9:16 background plate (`<place>, empty, no people, no text, 1080x1920, soft depth of field`) so the hero cut-outs animate over it with parallax. Never ask for a flat finished scene with the hero baked in: it cannot move.
