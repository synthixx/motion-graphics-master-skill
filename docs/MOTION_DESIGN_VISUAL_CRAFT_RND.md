# Motion Design & Visual Craft R&D — Motion Graphics Master

**Scope correction — 2027-01-01**

This research track is specifically about making better designed frames and animations. It is NOT about building a video editor, timeline application, Studio, or editing UI.

## Creative objective

Motion Graphics Master should be able to art-direct and produce original, contemporary motion design for any subject: premium title sequences, kinetic typography, editorial layouts, abstract and generative graphics, expressive 2D/3D forms, product visuals, sophisticated transitions, shader-based materials, and carefully choreographed movement.

No fixed template ceiling. Existing examples may be studied as references, but the system must invent compositions, visual systems, and motion behaviours from the brief.

## First research targets

### 1. Flair — shader and vector motion design
- Source: https://github.com/Pixerate/flair
- License stated by repository: MIT.
- Why it matters: shader effects, animated SVG, vector morphs, path motion, text treatments, 3D camera moves, transitions, multi-pass rendering, audio-reactive inputs, and time-addressable frame rendering.
- Study: shader authoring and uniform controls; SVG motion descriptors; path morphing; transitions; scene composition; motion primitives; how effects can be exposed as parameters without becoming canned templates.
- Potential transfer: build an extensible visual-effects vocabulary and compositing primitives for our renderer. Use effect descriptions as ingredients, not preset-led output.
- Verify: shader quality, deterministic output, antialiasing, export behaviour, browser/Node compatibility, and performance.

### 2. motion-kit — visual storytelling and design reasoning
- Source: https://github.com/kiselas/every-frame-is-code
- License stated by repository: MIT.
- Why it matters: the project emphasizes frame-by-frame code-driven scenes, cinematic lighting and weather, dimensional objects, character acting, camera movement, beat-aware storytelling, and visual examples.
- Study: scene description model, geometry from dimensional drawings, camera and lighting systems, materials, physical interaction, character posing/acting, continuity, and how written direction maps to visual decisions.
- Potential transfer: richer scene grammar and shot-specific design intelligence; stronger lighting, material, object construction, and spatial storytelling.
- Verify: inspect source and run representative scenes; distinguish implemented capabilities from showcase claims.

### 3. igorls/motion-graphics — art direction and custom look development
- Source: https://github.com/igorls/motion-graphics
- License: inspect the repository's current LICENSE and all bundled dependencies before reuse.
- Why it matters: short brief → distinct creative concepts → music map → treatment → custom shader look development → approved style frames → deterministic WebGL/Canvas rendering → fresh-eyes art-direction review.
- Study: concept differentiation, visual treatment writing, shader material language, style-frame approval, typography/footage compositing, motion blur, colour/grain finishing, and art-director critique.
- Potential transfer: a stronger creative decision process before animation begins, and less generic visual output.
- Caution: do not import its templates or copy its workflow wholesale. Extract reusable design reasoning and test against our own briefs.

### 4. Theatre.js — high-fidelity animation choreography
- Source: https://github.com/theatre-js/theatre
- Core license: Apache-2.0; the development Studio package is AGPL-3.0 according to its README.
- Why it matters: precise animation of 3D objects, HTML/SVG, generative art, and arbitrary values, with nuanced movement and music choreography.
- Study: keyframe interpolation, sequencing, animation state, camera/object choreography, and how complex motion remains controllable.
- Potential transfer: better timing curves, coordinated multi-object motion, and precise expressive animation.
- Caution: study the core runtime and algorithms; do not add the AGPL Studio package to our product without a separate license decision. Repository notes that 1.0 development has temporarily moved private, so verify current public source status.

### 5. AlgorithmicTypography — typography as a living visual material
- Source: https://github.com/MichailSemoglou/AlgorithmicTypography
- License stated by repository: MIT.
- Why it matters: glyph-outline analysis, type DNA, curvature-aware motion, positive/negative space animation, per-cell physics, wave fields, and audio-reactive typography.
- Study: font outline extraction, glyph curvature fields, counter-form relationships, optical centroids, type-driven rhythm, and per-glyph/per-cell motion.
- Potential transfer: typography that responds to its actual letterform geometry rather than applying the same generic reveal to every font.
- Caution: it is a Processing project. Port concepts and algorithms selectively; don't introduce Processing as a required runtime without proof.

## Additional visual research sources

- Theatre.js: https://github.com/theatre-js/theatre — nuanced choreography for 2D/3D and generative visuals.
- OGL: https://github.com/oframe/ogl — low-level WebGL and shader techniques.
- Three.js: https://github.com/mrdoob/three.js — procedural 3D geometry, lighting, cameras, materials, and post-processing.
- Hydra: https://github.com/hydra-synth/hydra — live-coded, composable video synthesis and generative visual systems.
- Motion Canvas: https://github.com/motion-canvas/motion-canvas — programmatic vector scenes, timing, and animated explanation.
- p5.js: https://github.com/processing/p5.js — creative coding, generative forms, drawing systems, and visual experimentation.
- mo.js: https://github.com/mojs/mojs — shape-led motion graphics, bursts, timing, and expressive easing.
- Anime.js: https://github.com/juliangarnier/anime — timeline, SVG and object animation techniques.

These are research sources, not a requirement to install every library.

## Design capabilities to research and build

1. **Art direction intelligence:** infer a visual concept from meaning, audience, tone, and subject; generate genuinely different design directions, not colour swaps.
2. **Composition intelligence:** hierarchy, grid, negative space, asymmetry, editorial balance, optical alignment, scale contrast, rhythm, and responsive safe areas.
3. **Contemporary visual language:** editorial, Swiss/grid-based, brutalist, minimal, kinetic, tactile, abstract, surreal, premium product, soft dimensional, and experimental visual systems — selected by brief and developed beyond clichés.
4. **Typography as form:** variable fonts, optical sizing, shaping, expressive line breaks, path typography, text masks, glyph geometry, typographic morphs, Urdu/Arabic and mixed-script support.
5. **Procedural 2D design:** vector forms, path operations, shape systems, generative patterns, layered illustrations, diagrams, data-driven visual storytelling.
6. **3D art direction:** custom geometry, bevels, deformation, particles, cloth/liquid-like motion where feasible, physically plausible lighting, materials, depth, camera choreography, and 2.5D integration.
7. **Shader and material craft:** noise fields, distortion, refraction, halftone, displacement, gradients, volumetrics, particles, procedural textures, custom transitions, and multi-pass compositing.
8. **Motion language:** anticipation, overshoot, weight, follow-through, secondary motion, inertia, spring dynamics, stagger, rhythm, pauses, continuity, and purposeful camera movement.
9. **Colour and finishing:** deliberate palettes, contrast, tonal hierarchy, grain, bloom, blur, texture, and output consistency.
10. **Sound-aware motion:** visual accents informed by beats, transients, phrasing, and emotional changes without making every object pulse to audio.

## Research protocol

For every candidate capability:
- Inspect source code and real output examples.
- Record repository URL, exact commit/tag, date inspected, license and dependency obligations.
- Identify what is genuinely new relative to our current system.
- Create a minimal isolated experiment inside a research branch or test composition.
- Compare the same brief against our baseline at the same resolution and frame rate.
- Evaluate design quality, originality, composition, typography, motion, depth, render determinism, performance, and failure behaviour.
- Integrate only the proven capability into the existing renderer and skill; preserve all current workflows and files.
- Add tests, documentation, source attribution where required, and a rollback path.

## First implementation sequence

1. **Visual audit:** inspect current skill and renderer to identify actual design weaknesses. Build a visual capability matrix, not a feature-count list.
2. **Design intelligence:** improve concept generation, art direction, composition, hierarchy, and visual differentiation.
3. **Motion craft:** research and prototype better easing, physics, choreography, camera movement, and temporal continuity.
4. **Typography:** deepen font geometry, expressive layout, path type, masks, morphs, and multilingual correctness.
5. **Procedural graphics and shaders:** add original 2D/3D forms, materials, distortion, particles, and transitions.
6. **Finishing and review:** create visual critique criteria and compare real rendered outputs, not code volume.

## Non-goals for this research track

- Building a video editor or timeline UI.
- Building a Studio application.
- Replacing our current rendering pipeline.
- Collecting template packs as a substitute for design intelligence.
- Treating a high effect count, star count, or README claim as proof of superior visual quality.

**Success means:** given an unfamiliar brief, the system can invent a coherent visual concept, design original scenes and motion, render them consistently, and pass a rigorous visual review — without relying on a fixed template.
