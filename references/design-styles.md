# Design: invent the look of every film (V11 design pass)

This is a master skill: no film is limited to one design, one template or the table below. Design the look from THIS
brief, brand and story, and write it in the plan as `- Style: <what it looks like> — because <one sentence about THIS
film>`. Any look is open: glass, clay, paper cut-out, risograph, blueprint, chrome, isometric toy world, neon night,
brutalist type, a mix of two, or something new. The one thing that is not open is **flat**: every look must pass the
bar below.

## Pick or invent a world
A world is six choices: **ground, material, type, camera, law of motion, sound**. The user's own look always wins; write its six from it.
1. Start from what the subject is made of or touched by (flour, tin, thread, glass, paper), not from its category.
2. Write three candidates of different kinds and drop the first one that came. `python S/scripts/ideas.py --worlds 3 --material "wool, chalk, brass pins" -p <film>` deals some.
3. To invent, take the material from the subject and the law of motion from another world: an accounting app in tin toys, a bakery as moving type.
4. Put the six in `spec.md`, split by `;` (`- World: ground; material; type; camera; law of motion; sound`). At least four differ from each of the last
   three films, unless it is a series. After delivery `python S/scripts/memory.py style -p <film>` remembers them.

Eight examples to bend or cross; a ninth, made for your subject, is welcome. All six choices of each are in `scripts/ideas.py`. Times are estimates
for 15 s on a GTX 970 class card (about 6 s per 3D frame); "2D" needs no 3D render.

| World | Fits | Cost | What you have to build |
|---|---|---|---|
| **Clay on twos** | food, toys, children, small shops | 3D, 180 frames, about 18 min | fingerprint clay, one swapped shape per pose, `onTwos` |
| **Sign painter** | shops, food, transport, festivals; Urdu and Latin | 2D | tin and studs; the brush, letters that write themselves and patterns along a path are in `parts.js` |
| **Paper workshop** | schools, stationery, how-to, stories | 2D | a torn edge, a fold that shades, contact shadows |
| **Type machine** | a strong sentence, music, events, no pictures at hand | 2D, the cheapest | letters that change weight and width, clean strip masks |
| **Drawing to real** | tools, products, engineering, building | one 2-3 s 3D shot, 6-9 min | the pencil line and the solid from the same model and camera |
| **Photo cut-outs** | founders, restaurants, shops, people | 2D | the user's own photos cut out, tape, a marker line |
| **Small model city** | delivery, property, travel, routes | one 3 s 3D shot, 9-40 min, then 2D from above | pieces that fall and settle, a smooth flight path |
| **Living screen** | apps and sites | 2D | the real screen in pieces (`capture.mjs`), a press that causes the next thing |

Learned from a 10 s sign painter film:
- Lay a photo of real painted tin into every ground (soft light). Give strokes a swell without a corner in the middle, or petals look folded from card.
- Uncover a letter along the path a hand would take. A straight wipe over finished type is not painting.
- One thing per panel. The film got better when one of four panels and one of four lines on the end card went.
- The thing the story hangs on comes towards the lens at its moment, throws a shadow and stays readable for half a second.

## The bar every look must pass (this is the only limit)
- **A designed ground, never a flat swatch or a void:** out of focus, textured, lit or built (`taste.md`).
- **Depth:** layers that part and a camera that travels (`depth_check.py`: camera ≥ 35 %, parallax ≥ 60 %).
- **Material and light:** surfaces react to one light logic (shadow, rim, blur, grain, reflection).
- **Real content:** the product's real UI, real numbers, real images; no grey placeholder bars (`film_lint`).
- **Hierarchy:** one focal object big (fill median ≥ 0.6), a type voice with contrast.
- **Motion that never dies:** still ≤ 35 %, no hold > 0.7 s, end hold ≤ 1.4 s (`rhythm_check`, `motion_check`).

## Directions measured so far (starting points to use, bend or mix, not a menu)
The numbers come from 12 measured UI reels (inside the 9:16 panel); reel names stay private.

| Style | Fits | Ground | Material | Type | Camera | Tells (don't) |
|---|---|---|---|---|---|---|
| **Glass over wallpaper** | app, OS, product UI reels | `Wallpaper` `glass-pills` / `glass-waves` in the brand hue, blur 18–30 px | frosted panels (`backdrop-filter` blur 20–28 px, white 70–86 %, 1 px light rim), white cards with soft wide shadow | big neutral sans, left, typed with caret, one highlighted word | push into the element that matters, pull back to context | glass cards on a void; glass on glass on glass; neon rims |
| **Clean light UI** | SaaS, docs, productivity, data | white or `white-glass`, very soft grey waves | real app chrome (`ui.tsx`), radius ≈ 3 % W, shadow 0 20 50 at 10–18 % | system sans, dark ink, 1 accent = the brand | same as above; menus open on cursor clicks | grey placeholder bars; dashboard walls; 3 accents |
| **Photo ground** | travel, lifestyle, hero headline over a place | `Wallpaper` `photo`, defocused 8–16 px, slow scale drift | white type with soft shadow; small glass chips | huge white headline over the photo, 3 lines max | slow drift on the photo, type blurs out at the cut | text over the busy part of the photo; full-sharp backgrounds |
| **Dark product** | hardware, launches, premium objects | near-black with one warm or cool light pool | the real product render or photo, rim light, reflections | thin large sans or none; numbers as heroes | orbit and push on the object, macro detail crops | generic glow on void; fake 3D blobs |
| **Flat print / editorial** | history, documentary, quotes, data stories | paper, newsprint, one ink colour | paper texture, halftone, real archive images | serif display + sans text | one travelling camera over a page/board | used for an app promo (reads as a slide deck) |

## Craft notes (what worked; use them where they serve the film)
- Mix directions freely when the story asks; keep one light and colour logic so the film reads as made by one hand.
- The brand's real colour leads; glass takes its colour from what is behind it.
- When the film shows clicks, give it its own cursor (`Cursor variant="brand"` or a new one drawn for the brand) on a
  curved `cursorAt()` path; the target answers within 2–3 frames of the press (a menu opens, a row fills).
- App promos often end on the app icon (`AppIcon`); any ending works if it lands and stays alive ≤ 1.4 s.
- Sound: events only (type, click, land, notify, open, hero) from `public/sfx/ui` over the music. No whoosh
  (`film_lint` fails it).

## Worked example: two glass reels (measured)
One worked example, not a template. Two 9:16, 14.5 s, 60 fps reels were built in the glass direction after the
reference UI reels and fixed until every gate passed. What moved the numbers (most of it holds for any look):
1. **Frame 0 is never empty.** The hook starts already half typed (`at` = −1 s) on a 0.78 white frost over the
   wallpaper; the frost lifts on the drop (beat 4) and the first UI part drops in on the same beat.
2. **Three planes and a hand that never stops.** Wallpaper at depth 0.3, headlines at 0.2 (so a push never crops
   them), UI at 1.0; camera = keyed pushes to the active element (scale 1.06–1.18, soft in-out legs) plus a float of
   ~26–30 px on periods of 47–61 f. Without the float the first render was 56 % camera / 50 % parallax (FAIL); with it
   and the planes, 63 % / 75 %.
3. **One object, many states.** Notification → list card, prompt box → storyboard → gate sheet → phone
   (`SharedElement`, 22 f soft in-out); the cursor clicks, the target answers within 2–3 f.
4. **Headlines at the top, UI below.** A typed 2-line headline at y ≈ 110–330 px per message; the card fills ~87 % of
   the width below it (fill median 0.87, small frames 5 %).
5. **The end card stays alive and short.** Lens reveal from the last UI part, icon lands with rings that keep
   expanding, slow push, wordmark + one line; ≤ 1.4 s after the last landing (a 3.2 s hold failed rhythm and motion).
6. **Sound per event, quieter than you think.** Music 0.72, every SFX × 0.85: −14.8 LUFS, −1.5 dBTP (0.85 music
   peaked at −0.1 dBTP).
