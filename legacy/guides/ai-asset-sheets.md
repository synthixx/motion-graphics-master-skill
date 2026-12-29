# AI asset sheets + Look Lock: 2-3 images carry a whole video

Idea: the agent cannot draw premium objects, an image generator can, but only one image at a time. So the agent writes
**2-3 prompts**; the user pastes them into any image generator (ChatGPT image, Gemini, Ideogram...). The agent cuts the
sheets into cut-outs, builds ALL motion, graphs and type in code, then checks the film against the style frame.
Motion is code, never AI. Numbers/graphs are code. Pictures are AI only where they must look photographic or sculpted.

## The three images (Look Lock)
| | Image | Holds | Used for |
|---|---|---|---|
| **A** | **Hero sheet** | as many items as the script needs (≤ 6 at 2048 px, 9+ only at 4096 px; wide gutters or touching items merge) (objects, characters, a pose strip of one character, state pairs such as bulb off/on, door shut/open) | cut-outs (`split_sheet.py`) the film animates |
| **B** | **Ground + parts sheet** | ≤ 6 background plates (paper with light, window panes, gobo shadow, grid, texture) and graphic parts (ribbon, tape, frame, torn paper, sticker shapes) | grounds and overlays; cut or used as a full-frame ground |
| **C** | **Style frame** | ONE finished keyframe of the film: ground + hero + type position + palette, the exact look wanted | **not cut**: it is the reference the review compares against (`style_match.py`) |

2 images (A + C) are enough for a ≤ 25 s film with one look and ≤ 6 heroes; 3 (A + B + C) for 30-60 s or when the
grounds should be photographic. Heroes that no longer get ≥ 700 px each → a second A sheet in the SAME style line (copy the line verbatim).
Order: write C's prompt first (it fixes the palette), reuse its palette words in A and B.

## Resolution gate (measured: a 1254 px sheet of 9 items gave 140-390 px heroes, soft at 600-1000 px)
Ask for the highest resolution (4096 px or 2048 min). Items need ≥ 700 px on the long side. Fewer items per sheet beats a
bigger grid. If a hero is soft: upscale 2.5x (PIL LANCZOS ×2.5 after the cut) as a fallback, or re-ask for that one item.

## Prompt template for A (keep the "no ..." lines: they make the cut clean)
```
Create ONE image (4096x4096 if possible): an asset sheet of <N> separate items for a motion-graphics video,
arranged in a neat <3x2> grid, each centred in its own cell with generous empty space around it.
Background: one flat, uniform, solid <#E8E8E8 light grey; #00B140 green if items are white/grey; #FF00FF if green> colour.
No gradient, texture, floor, drop shadows, reflections or cell borders.
Style: <style line = the look: material, lighting, colour grade, same for every item>. Every item complete, nothing cropped,
nothing touching another. No text, letters, numbers, logos or watermark.
Character (same person in every pose): <age, build, hair, skin, clothes + colours>.
Items, left to right, top to bottom:
1. <object + material + 3/4 view>   2. ...
```
Rules: object + material + angle, never a scene. Describe a character ONCE. State pairs (bulb off/on) are two items.
Ask for plain hands/faces only if the person is fictional; a realistic real person needs the AI-disclosure label.

## Prompt template for B (grounds + parts)
```
Create ONE image (4096x4096): a sheet of <N> separate full-frame-ready design plates for a vertical video, 2x3 grid,
thin neutral gutters. Plates: 1 <cream paper with a soft window-light diagonal>, 2 <plant-leaf shadow on paper, 8 % opacity>,
3 <grid paper>, 4 <torn paper strip, transparent look on flat grey>, 5 <blue ribbon wave on flat grey>, 6 <caution tape>.
Palette: <same words as the style frame>. No text, no people, no logos.
```

## Prompt template for C (style frame)
```
One finished 9:16 frame (1080x1920) of a short motion-graphic video: <ground>, <hero object, where, how big, cropped by which edge>,
<small setup line + one huge key word in the accent colour>, <2 gobo/star/ring accents>. Palette: <3 colours max>. Premium editorial
look, soft light, no clutter. This is a style reference only.
```
Text in C may be gibberish; only palette, depth, lighting, crop and balance are read from it.

## Review after the build (the "how will it be judged" half)
1. `node qa-stills.mjs <mid-frame of each card>` → stills.
2. `python scripts/style_match.py style.png out/stills/*.png --board out/style_board.jpg` → PASS (median palette dE ≤ 28, brightness gap ≤ 0.25)
   and LOOK at the board: same palette, same light, hero scale like the style frame.
3. Then the usual smooth_check / bar_check / mix_check. A DRIFT result means: fix the ground or tint, not the plan.

## Legal / honesty
AI sheet items are the user's generations: log them in credits (`"source": "AI asset sheet (<generator>)"`). Realistic people → YouTube AI
disclosure. Never ask the generator for a real person's likeness, a brand logo, or a copied reference frame.
`python scripts/split_sheet.py <sheet> <outdir> --names a,b,c` (needs numpy, Pillow, scipy; `--key` skips rembg, fine for green/magenta) writes cut-outs + `index.jpg`: look at it before use.
