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


---

# Art Direction Intelligence

This is a decision method, not a style preset or a list of templates. Invent a visual language from the meaning of the brief. Never force every subject into the same house look.

## 1. Read the brief before choosing the look

Extract:
- **Subject:** what is actually being explained or shown?
- **Audience:** what do they already know, and what must become clear?
- **Promise:** what should the viewer understand, feel or remember?
- **Emotional movement:** how should the feeling change from opening to ending?
- **Proof:** which real object, action, number, person or event makes the claim tangible?
- **Constraints:** brand, language, aspect ratio, platform, footage, accessibility, runtime and production limits.

Separate factual content from metaphor. A metaphor may clarify an idea; it must not imply a false fact.

## 2. Generate divergent visual directions

Before settling on a look, propose at least three directions that differ in their underlying visual idea—not merely their palette, font or background.

Each direction states:
1. A one-sentence visual thesis.
2. The central metaphor or physical principle.
3. Composition grammar: scale, grid, asymmetry, negative space, focal path and depth.
4. Typography role: narrator, object, architecture, texture, or restrained label.
5. Material and light logic.
6. Camera behaviour and motion personality.
7. Transition logic tied to meaning.
8. Why this direction suits this particular subject and audience.
9. Its main risk and how to avoid it.

Reject directions that could be swapped between unrelated subjects without changing anything. That is a sign of generic art direction.

## 3. Choose on meaning, not novelty alone

Evaluate each direction against:
- semantic clarity;
- emotional fit;
- originality relative to the brief and the other directions;
- visual hierarchy at phone size;
- feasibility in the existing renderer and available assets;
- consistency across scenes;
- room for a memorable payoff.

A visually spectacular direction loses if it hides the message. Do not equate more effects, more objects, more movement or more detail with better design.

## 4. Build a visual system, not a template

Define relationships rather than fixed coordinates:
- hierarchy rules and scale contrast;
- grid logic and intentional grid-breaking;
- negative-space behaviour;
- focal-point order and eye path;
- colour roles (ground, structure, signal, warning, emphasis);
- type roles and responsive size relationships;
- material families and physically plausible light response;
- depth layers and parallax limits;
- motion vocabulary, acceleration, weight and settle;
- transition grammar and continuity anchors.

Allow the system to change when the story changes. A consistent visual identity does not mean every shot has the same layout.

## 5. Composition checks

For every key frame, answer:
- What is the first thing seen?
- What is the second thing understood?
- Where does the eye travel next?
- What is deliberately empty?
- What is the visual anchor through the movement?
- Does the composition still read when reduced to a small screen?
- Does the subject silhouette remain distinct from the background?
- Is any element decorative without helping meaning, rhythm or atmosphere?

Use optical alignment when geometric centring looks wrong. Respect visual mass, glyph shape, perspective and movement direction. Never solve every problem by centring everything.

## 6. Typography as designed matter

Treat text as language first and shape second:
- Preserve exact spelling, names, numbers and meaning.
- Design for the actual script: Latin, Urdu, Arabic or mixed-script content must not be treated as interchangeable glyph sets.
- Check shaping, ligatures, joining, diacritics, punctuation, line breaks and fallback fonts.
- Use variable-font axes, optical sizing, weight and width intentionally where supported.
- Animate word groups, glyphs, counters, outlines or masks only when the reading order remains clear.
- Use text as architecture or physical material only when the concept earns it.
- Never distort or fragment essential copy beyond legibility.

## 7. Motion direction

Every movement needs a cause. Describe:
- what initiates it;
- what carries its weight;
- whether it is driven, elastic, fluid, mechanical, organic or restrained;
- anticipation, primary action, follow-through and settle;
- what remains anchored;
- what changes in depth;
- how the movement hands the viewer's attention to the next beat.

Avoid random easing changes and constant motion. Holds are designed moments. Motion should reveal, compare, transform, connect or emphasize.

## 8. Style-frame and motion test

Before building the whole film:
1. Create one representative still/style frame for the chosen direction.
2. Create one short motion study with a clear beginning, action and settle.
3. Test the most difficult typography and language case.
4. Test the most demanding material, lighting or depth effect.
5. Review at delivery size and at reduced phone size.
6. Only then expand to the full scene sequence.

A style frame is a test of the visual system, not a finished template.

## 9. Independent critique and revision

Score each direction and rendered sequence separately for:
- message clarity;
- focal hierarchy;
- originality;
- composition and negative space;
- typography and language fidelity;
- depth, materials and lighting;
- motion quality and continuity;
- emotional fit;
- finishing and consistency.

For every criticism, cite a frame/time and describe the visible issue. "Make it premium" is not an actionable critique. A repair must identify cause, specific change and regression check.

Do not let the same model invent, approve and certify its own output. Seek a blind human review for meaningful creative-quality claims.

## 10. Learn without overfitting

Record lessons in the craft-learning ledger. Keep a lesson project-scoped unless independent briefs support generalization. A user's explicit brand preference is a constraint for that brand, not a universal design law.

Do not automatically promote model suggestions, unverified reference interpretations or one-off successful tricks. Test the lesson against a baseline and a genuinely different brief before proposing it for wider reuse.

## Output expected from the art director

For each project, produce:
- brief interpretation;
- three divergent visual directions;
- chosen direction and reason;
- visual-system specification;
- scene-by-scene composition and motion intent;
- representative style frame and motion test;
- risks, tests and review notes.

This process must leave the existing visual-plan schema and renderer intact. Translate approved decisions into the current plan format; do not replace the compiler with another system.
