# Design: twelve styles to choose from, a new idea in every film

The user chooses the style; when nobody does, it is modern product-film motion design (style 1). The user's own look always wins. Write the choice in the plan as
`- Style: <what it looks like> — because <one sentence about THIS film>`.

## The style menu (the first question of every film)
The user picks from a picture: `assets/styles.jpg`, one play button in twelve looks. Offer the two or three that fit the film, with a reason each; they may also mix two, bring a video, or describe their own.
"You decide" = 1 for a product, otherwise the one the subject is made of. Ground stays light unless they want dark. The row says how a style is built; the film's own hue, objects and idea come on top.

| # | Style | Looks like | Fits | Material and light | Moves | Cost | Goes wrong when |
|---|---|---|---|---|---|---|---|
| 1 | **Clean product** | white cards on near-white, one soft glow | apps, SaaS, services | `sheet`, `ground`, `sweep`; wide shadow in the film's hue | short blur in, no bounce | 2D | every film gets the same hue and card |
| 2 | **Liquid glass** | clear, thick drops of glass that bend what is behind them | apps, phones, music, fashion | `liquidGlass` for the hero and one control, `glass` for panels with text; over a colourful picture or shapes in motion | glides like a lens, squeezes 4-8 % when tapped, drops merge | 2D, slow frames: one or two clear pieces at a time | nothing colourful lies behind it; text on clear glass; glass on glass |
| 3 | **Soft 3D clay** | round, matt, toy-like things | food, children, learning, friendly apps | plate with clay material; softbox from the upper left, wide soft shadow | squash 8-12 %, poses held with `onTwos` | 3D | drawn with 2D gradients when it is on screen for long |
| 4 | **Real 3D** | a photographed place or object | hardware, food, places, stories | `film/plate.py`: real sizes, one sun or lamp, depth of field | long camera moves, gravity | 3D, the most | the whole film is 3D on a slow computer |
| 5 | **Living blob** | one glowing drop that becomes everything | AI, voice, music, finance | `liquid` with a light core, dark edge, two highlights | breathes 3 %, spreads and recoils 10 % | 2D | it only wobbles and never turns into the thing the film is about |
| 6 | **Moving type** | huge words that act out what they say | strong sentences, events, music | one heavy sans, two colours | words fall, stretch, push each other | 2D, the cheapest | more than seven words at once |
| 7 | **Bento grid** | tiles of different size, one idea in each | many features, launches, yearly reviews | flat tiles, one in the accent; a real screen or number in each | tiles swap size; the camera dives into one | 2D | all tiles are equal, or stand still |
| 8 | **Paper cut-out** | layers of coloured paper | schools, stories, festivals, food | torn or cut edges, contact shadow per layer | layers slide and fold, 12 poses a second | 2D | it is used for software nobody links with paper |
| 9 | **Sketch to real** | a pencil line becomes the finished thing | tools, building, design, "how we made it" | `stroke` on grid paper, then the solid from the same outline | line first, colour floods in from the pen | 2D, or one 3D shot | line and solid do not match exactly |
| 10 | **Bold blocks** | thick outlines, flat loud colours, hard shadows | youth brands, sales, food, games | 8-10 px ink line, shadow with no blur | hits in 2-3 frames, stamps, stacks | 2D | soft shadows or thin type sneak in |
| 11 | **Little city** | a small world seen from above at an angle | delivery, property, travel, logistics | three tones per block (top, left, right), one sun | blocks drop and settle, a route runs through | 2D for flat blocks, 3D for real ones | it has no path to follow |
| 12 | **Photo collage** | cut-out photos, tape, marker lines | founders, shops, history, fashion | the user's own or licensed photos, one print colour | pieces are placed by hand, uneven | 2D | stock faces stand in for real people |

There are no finished packs behind these twelve, on purpose: a pack makes every film look like the last one. The row gives the kind; the film's own `design.json`, sheet and objects are made new each time.
The picture is a sketch of each look, not a template: `film/styles/film.mjs` draws it. Styles 3 and 4 need Blender for a real shot; say what that costs here (`start.py machine`) before the user decides.

## The house look, style 1 (names in backticks are in `film/grounds.js` and `film/parts.js`)
| Part | Default |
|---|---|
| Ground | near-white, one or two large soft glows of ONE hue that drift slowly (`ground`). Light, never dark unless the user asks |
| Type | one clean sans in medium weight (Geist, Inter, Instrument Sans, Manrope); the accent runs through words as they land and leaves ink (`sweep`) |
| Material | real interface pieces large enough to read: white, thin edge, soft shadow in the film's hue; they lean in space and settle flat (`sheet`, `lean`) |
| Thread | one object carries through by changing: a button inside a sentence grows, is clicked, opens a card, ends as the logo (`morph`) |
| Motion | short blur on arrival, no bounce, no whole-scene fades |
| End | mark and name stand still while the light drifts |

**New in every film:** the hue (the brand's own, or one the subject gives; never purple-blue out of habit), where the light stands, the objects, the camera and the idea.
Think of three ideas of different kinds and drop the first one that came; `python S/scripts/ideas.py --worlds 3 -p <film>` deals some, all in this look.

The spec's `- World:` line holds six choices split by `;`: **ground; material; type; camera; law of motion; sound**. Ground, material and type may stay in the family;
the rest should differ from the last three films, unless it is a series. After delivery `python S/scripts/memory.py style -p <film>` remembers them; its likeness note is no failure.

## Craft worlds: only when the story is about one, or the user asks
Paper, paint, clay, wood and drawn props look old-fashioned as a default. Times are estimates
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

## The bar every look must pass
- **A designed ground, never a flat swatch or a void:** a soft hue in motion, or a real photo out of focus (`taste.md`).
- **Depth:** layers that part and a camera that travels (`depth_check.py`: camera ≥ 35 %, parallax ≥ 60 %).
- **Material and light:** surfaces react to one light logic (soft shadow in the film's hue, blur, reflection).
- **Real content:** the product's real UI, real numbers, real images; no grey placeholder bars (`film_lint`).
- **Hierarchy:** one focal object big (fill median ≥ 0.6), type contrast by size and colour.
- **Motion that never dies:** still ≤ 35 %, no hold > 0.7 s, end hold ≤ 1.4 s (`rhythm_check`, `motion_check`).

## Directions measured so far (the first row is the default)
The numbers come from 12 measured UI reels (inside the 9:16 panel); reel names stay private.

| Style | Fits | Ground | Material | Type | Camera | Tells (don't) |
|---|---|---|---|---|---|---|
| **House look** | products, apps, SaaS, explainers | near-white with a drifting glow of one hue | real app chrome, radius ≈ 3 % W, wide shadow at 10–20 % | clean sans, near-black ink, 1 accent | push into the active element; menus open on clicks | grey placeholder bars; dashboard walls; 3 accents |
| **Glass over wallpaper** (style 2 with frosted panels) | app, OS, product UI reels | `Wallpaper` `glass-pills` / `glass-waves` in the brand hue, blur 18–30 px | frosted panels (`backdrop-filter` blur 20–28 px, white 70–86 %, 1 px light rim), white cards with soft wide shadow | big neutral sans, left, one highlighted word | push into the element that matters, pull back to context | glass cards on a void; glass on glass on glass; neon rims |
| **Photo ground** | travel, lifestyle, hero headline over a place | `Wallpaper` `photo`, defocused 8–16 px, slow scale drift | white type with soft shadow; small glass chips | huge white headline over the photo, 3 lines max | slow drift on the photo, type blurs out at the cut | text over the busy part of the photo; full-sharp backgrounds |
| **Dark product** (on request) | hardware | near-black with one warm or cool light pool | the real product render or photo, rim light, reflections | thin large sans or none; numbers as heroes | orbit and push on the object, macro detail crops | generic glow on void; fake 3D blobs |
| **Flat print / editorial** (on request) | history, documentary | paper, newsprint, one ink colour | paper texture, halftone, real archive images | serif display + sans text | one travelling camera over a page/board | used for an app promo (reads as a slide deck) |

## Craft notes (what worked; use them where they serve the film)
- Keep one light and colour logic so the film reads as made by one hand.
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
4. **The UI fills the frame** (~87 % of the width, fill median 0.87). These two reels held a headline above it in every shot;
   do not copy that, it reads as a slide. Where words live instead: `visual-devices.md`, "Words in the picture".
5. **The end card stays alive and short.** Lens reveal from the last UI part, icon lands with rings that keep
   expanding, slow push, wordmark + one line; ≤ 1.4 s after the last landing (a 3.2 s hold failed rhythm and motion).
6. **Sound per event, quieter than you think.** Music 0.72, every SFX × 0.85: −14.8 LUFS, −1.5 dBTP (0.85 music
   peaked at −0.1 dBTP).
