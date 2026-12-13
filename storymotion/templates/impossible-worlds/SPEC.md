# Impossible Worlds — flagship template

**Status:** first premium prototype, added on a feature branch. Original visual system, not a recolour of an existing look.

## The idea

Make invisible ideas physical in a way the viewer understands instantly: a tiny worker repairs a giant clock; a miniature crew climbs a phone like a skyscraper; a cutaway brain becomes a living city; a small doorway opens into an oversized world.

The system is built around **scale contradiction + physical interaction + reveal**. It is not a collection of random 3D objects. Every hero must explain the spoken line.

## Art direction

- **World:** bright warm-ivory editorial studio with architectural cobalt shapes, coral signals and restrained brass detail. Light theme by default; do not switch to dark unless the script calls for it.
- **Materials:** tactile plaster, brushed brass, painted wood, frosted glass and paper. One dominant material per film, one contrast material.
- **Palette:** ivory is the canvas; cobalt is structure; coral marks the important change; brass is a rare highlight. No rainbow palette.
- **Typography:** oversized editorial key word, smaller spoken setup, tiny technical labels only when they clarify scale. Type may sit behind or beside the hero, never across its focal interaction.
- **Depth:** use foreground occluder, hero group and background geometry when the composition benefits. Different motion rates create parallax.
- **Finish:** controlled contact shadows, subtle grain, restrained bloom and one motivated light sweep. No random particles or decorative noise.

## Composition grammar

Each card must choose a different spatial mechanism:
1. **Forced perspective:** a foreground object dominates while a tiny figure reacts at a believable distance.
2. **Miniature diorama:** a self-contained micro-world on a compact plinth; the whole group remains one removable cutout.
3. **Architectural cutaway:** one object opens to reveal a system inside; use depth layers, not a flat infographic.
4. **Scale transition:** a camera push or match-size transition makes a small object become a world-sized structure.
5. **Impossible interaction:** a character physically changes, carries, repairs, opens or climbs the hero object.

Do not use the same mechanism on adjacent cards. Do not default to a centered hero on a circle. A platform is allowed only when it belongs to the grouped asset or the scene's designed environment.

## Motion direction

- Start with the visual contradiction already legible or reveal it within the first 1.5 seconds.
- Land major elements in 8–12 frames; use longer holds for complex miniature detail.
- Move camera and hero with different rhythms. The hero can settle while the camera continues a slow push.
- Transitions preserve a visual relationship: match scale, follow a moving edge, pass behind a foreground object, or reveal the next layer.
- Reserve the strongest transformation for the central or final story payoff.
- Sound follows physical action: one tactile impact, slide, latch, gear, paper or low air cue. Avoid stacking sounds.

## Four-card sample map

| Card | Script beat | Visual mechanism | Asset group | Camera |
|---|---|---|---|---|
| 1 | A tiny delay can change the whole result | tiny clockmaker beside an enormous clock mechanism | clockmaker-world.png | low forced-perspective push |
| 2 | One small task becomes a giant system | miniature crew climbing and operating a huge phone | phone-city.png | diagonal crane / scale reveal |
| 3 | A better system changes how everything connects | cutaway brain-city with roads and tiny operators | brain-atlas.png | top-down reveal into oblique view |
| 4 | The real shift is seeing the bigger picture | tiny founder opening a monumental doorway | doorway-world.png | dolly through the opening |

The sample text is structural only. For a real film, rewrite the script for the topic, then map each spoken line to a visible metaphor.

## Asset handoff

Use asset-sheet.prompt.md. Prefer 4–6 strong grouped assets at 2048–4096 px over a crowded 3×3 sheet. Complex miniatures should get their own image if cell resolution would make tiny people unreadable. All assets stay on flat #00B140 and must be fully inside the cell.

## Build

1. Create the StoryMotion project and prepare build/words.js with actual voice word timings.
2. Split the generated sheet with storymotion/scripts/split_sheet.py; inspect index.jpg and confirm clean edges.
3. Copy look.jsx to the project's build/look.jsx; rename asset files to match the film's concepts.
4. Open the film's own EffectCraft project, then run kit/build_look.sh <project> impossible-worlds 4.
5. Render contact-sheet stills at hook, first reveal, mid-beat and payoff. Inspect typography, cutout edges, silhouette, overlap and rhythm before opening Studio for owner review.

## Acceptance criteria

- A still from every card looks like a deliberately art-directed poster.
- Four cards show at least four different composition systems.
- Every hero is semantically tied to the spoken phrase.
- No generic stock-photo posing, repeated black-suit figure, or decorative object without a story job.
- Key text is legible on a phone at 9:16.
- No unverified render, timing or compatibility claim. This spec does not claim a proof render has been run.
