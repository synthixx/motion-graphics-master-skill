# V4 — Autonomous Motion Design Engine

## Purpose

Evolve the root motion-graphics-master skill from free-form shot prompting into a structured creative-to-render pipeline. The system must design original visuals, specify how each designed element is animated, render deterministically, inspect the actual result and report verified limitations.

## V4 architecture

1. **Reference intelligence** — dense timestamped samples, scene-change candidates, regional pixel-change evidence, optional optical-flow estimates and human/vision review notes.
2. **Semantic beat intelligence** — identify meaning, entities, actions, contrast, emotional intent, proof and payoff. A model proposes interpretations; the Director verifies them against the script and sources.
3. **Creative exploration** — multiple distinct concepts per important beat; weighted selection; rejected alternatives recorded to prevent template reflex.
4. **Visual Bible and scene design** — composition, silhouette, geometry, material, typography, light, shadows, environment, depth and camera are designed before animation.
5. **Object-level motion specification** — independent scalar tracks, camera tracks, choreography phases, transition continuity and sound-event anchors.
6. **Hybrid rendering** — 2D/2.5D Remotion remains the stable baseline; true 3D is enabled only behind version-pinned package and render fixtures; pre-rendered 3D may be used for selected complex hero shots.
7. **Independent QA and repair** — technical, sync, semantic, motion, visual taste, sound and asset-rights checks remain separate gates.

## Implemented in this first V4 foundation PR

- scripts/reference_lab.py: timestamped frame sampling at a user-selected rate, regional pixel-change metrics, optional sparse optical-flow evidence, candidate cuts, CSV and review notes.
- scripts/visual_compile.py: validates semantic beat coverage, scene concepts, focal composition, object design anatomy, choreography phases, separate camera tracks, per-property keyframes and sound events; compiles a deterministic motion timeline manifest.
- schemas/visual-plan.schema.json: structured plan contract.
- assets/kit/motion-spec.ts: deterministic scalar, vector and hex-colour keyframe evaluator plus cubic Bezier path sampling.
- assets/kit/visual-plan-player.ts: frame adapter that evaluates compiled scene timelines, object state, independent camera tracks and frame-aligned sound events.
- A Remotion fixture and CI checks exercise the new motion evaluator without adding new rendering dependencies.
- `assets/kit/visual-plan-renderer.tsx`: maps compiled object state plus explicit `design.render` descriptors into eight reusable deterministic Remotion constructions: paper, glass, metallic orb, route, editorial type, device frame, data bars and process node.
- `references/visual-rendering.md` and the visual-plan schema document/validate those render descriptors; the Python compiler warns when a state-only object has no visible construction recipe.
- `tests/remotion-worlds-smoke/src/VisualPlanSmoke.tsx`: a multi-scene fixture renders all eight constructions to MP4 and a contact sheet in CI.

## Deliberately not claimed as complete

- Natural-language semantic understanding is still performed by the agent/Director, not by the Python validator.
- Optical-flow labels are approximate signals; they do not identify persistent objects or prove camera motion.
- The compiler does not yet construct arbitrary geometry, generate images, rig characters or author complex meshes.
- The new renderer only constructs eight explicit CSS/SVG/2.5D object families. It does not generate photographic assets, arbitrary meshes, articulated characters or physics-based materials, and it rejects missing/unknown render descriptors.
- Typed scalar/vector/hex-colour interpolation and a deterministic cubic Bezier path evaluator have been added in the follow-up motion-kernel phase. The compiler still does not compile shape morphs, masks, particles or articulated skeletons.
- True 3D is not shipped by this PR; no @remotion/three version is added without a pinned render fixture.
- No full topic/script/user-voice autonomous MP4 workflow is claimed until the release gates below pass.

## Next release gates

1. Expand reference lab with shot-level visual annotations and optional tracked-region identities, then calibrate against manually labelled samples.
2. Add richer typed properties: vectors, paths, bezier/cubic curves, colour/material ramps, masks and shape morphs.
3. Expand the first eight primitive renderers into visual-system-level scene builders, transitions and authored asset adapters; cover every supported system with designed-image fixtures rather than treating the primitive gallery as final art direction.
4. Build one pinned true-3D hero fixture after verifying the current Remotion dependency matrix.
5. Add design-frame fixtures for Product Theatre, Object Theatre, Miniature Worlds and Kinetic Editorial; inspect actual rendered images.
6. Add a critic evidence contract that references full-speed clips/motion strips and frame/time evidence.
7. Run topic-only, supplied-script and user-voice production benchmarks; measure render quality and local-machine resource use.

## Release law

A valid JSON plan, compiled timeline or rendered MP4 is not automatically a premium film. All quality gates must be independently run. If a capability is not implemented or a check is unavailable, record NOT_RUN and keep the release status honest.
