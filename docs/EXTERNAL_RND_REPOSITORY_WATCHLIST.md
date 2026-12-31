# External R&D Watchlist — Motion Graphics Master

**Created:** 2026-12-31  
**Purpose:** Maintain a living research loop so Motion Graphics Master keeps learning from stronger specialist projects without surrendering its own architecture, creative freedom, or production workflow.

## Operating principle

This is a research watchlist, not a dependency list and not a template catalogue. A repository is valuable when it demonstrates a capability, engineering method, visual result, or production workflow that is measurably better than our current implementation.

Never copy a project wholesale because it is popular. For every candidate:
1. Inspect the actual source implementation, not only its README or demo.
2. Identify the exact capability gap in Motion Graphics Master.
3. Check license, dependency licenses, attribution obligations, maturity, hardware requirements, and maintenance activity.
4. Build a small isolated proof of concept or reproduce a benchmark.
5. Compare output quality, determinism, render time, memory, and failure behaviour against our baseline.
6. Integrate only if it wins; preserve our current workflow, renderer, Studio, storymotion, file formats, and user-facing commands.
7. Record source commit, files studied, license decision, tests, benchmark evidence, and rollback path.

No artificial creative ceiling. Safety, correctness, portability, and quality gates are engineering constraints, not limits on what the system may design.

## Priority research candidates

### 1. OpenKatana — closest agent-driven production workflow study
- Repository: https://github.com/rk0neki/OpenKatana
- License: Apache-2.0.
- Why study it: one editable project shared by agent, Studio, CLI, and MCP; reference-edit analysis; timeline operations; transcript editing; object tracking and auto-reframe; colour matching; audio tools; shader effects; render queue and performance options.
- Study first: docs/TOOLS.md, docs/TIMELINE.md, docs/STUDIO.md, docs/RENDERING.md, docs/SHADERS.md, and implementations behind analyze_reference, transcript_edit, track_object, auto_reframe, match_color, workers, and render queue.
- Potential gains: reference-video deconstruction, edit-by-transcript, shot/object-aware motion, editor/agent concurrency, render scheduling, and measurable editorial QA.
- Caution: it is a separate editing engine. Learn its methods; do not replace our existing renderer or Studio.

### 2. Beutl — agent and human editing the same native timeline
- Repository: https://github.com/b-editor/beutl
- License: MIT.
- Why study it: agent edits become ordinary layers, keyframes, and effects in the open project; shared undo history; node graphs; GPU rendering; 3D scenes; audio visualizers; extensions; project version history.
- Study first: agent command/MCP architecture, project model, undo/redo transaction model, node graph, text/glyph animation, shader/effect pipeline, and render/export path.
- Potential gains: reliable human takeover, reversible agent edits, procedural node composition, and timeline-native agent actions.
- Caution: large C#/.NET/Vulkan application. Treat as an architectural reference, not a runtime dependency.

### 3. EffectCraft — compositor and effects engineering
- Repository: https://github.com/storytold/effectcraft
- License: MIT OR Apache-2.0.
- Why study it: Rust compositor, layer/property model, keyframe interpolation, mattes, blend modes, expressions, 3D cameras/lights, effect stack, Lottie I/O, scriptable commands and MCP.
- Study first: effect graph and parameter schema, matte/compositing implementation, text/layer model, camera/light model, expression evaluation, project serialization, and render determinism.
- Potential gains: more sophisticated compositing, effect parameter consistency, nested scene semantics, and a more capable bridge from AI intent to editable scene operations.
- Caution: project describes itself as alpha and says compatibility/render fidelity are still being refined. Benchmark specific features before trusting output. Avoid pulling in the full Rust engine.

### 4. rudywizz-motion — cinematic visual language and procedural storytelling
- Repository: https://github.com/Rudywizz/rudywizz-motion
- License: MIT (README).
- Why study it: procedural cinematic scenes, 3D camera moves, kinetic typography, character-led stories, world-map flights, shader transitions, code-generated sound effects/music, motion blur, and a large real-render gallery.
- Study first: camera choreography, scene composition, typography systems, shader transitions, character acting/lip-sync workflow, audio synthesis, and gallery generation/visual regression.
- Potential gains: broader non-template visual vocabulary, stronger cinematic staging, camera language, character storytelling, and richer sound design.
- Caution: compare actual renders and source quality; a large gallery is not proof that every style is production-ready.

### 5. AI Motion Studio — ecosystem and tool-routing map
- Repository: https://github.com/gmidave/ai-motion-studio
- Toolkit README presents an MIT license; its bundled tools have separate licenses and terms.
- Why study it: maps a multi-engine workflow across Remotion, HyperFrames, Motion Canvas, Manim, Blender, Three.js, audio, captions, and editing tools; agent routing and modular installation.
- Study first: routing rules, tool selection criteria, hardware profiles, pipeline scripts, and its catalog of underlying projects.
- Potential gains: choose the best specialist engine per shot instead of forcing every visual through one renderer.
- Caution: use as a discovery/indexing source only. Never assume the toolkit's MIT label covers its 38 external tools. Audit every dependency independently.

## Secondary watchlist — inspect when a concrete gap appears

- Motion Canvas: https://github.com/motion-canvas/motion-canvas — procedural TypeScript animation, scene orchestration, live preview.
- Manim Community: https://github.com/ManimCommunity/manim — mathematical/technical visual explanation and deterministic vector animation.
- Three.js: https://github.com/mrdoob/three.js — WebGL/WebGPU 3D scenes, materials, cameras, lighting, post-processing.
- Motion Editor: https://github.com/mithunflab/motion-editor — GPU-based editor concepts, per-glyph animators, graph editor, 3D layers, masks and deterministic export. License is AGPL-3.0; do not copy code into this project without a separate compatibility review.
- Motion Graphics Studio: https://github.com/brylie/motion-graphics-studio — ISF shader timeline, automation lanes, WebGL2 compositing.
- Nemo: https://github.com/mysteropodes/nemo — keyframe motion design, frame-by-frame vector drawing, automatic inbetweening; GPL-3.0, code reuse requires a separate license review.
- MyMotionStudio: https://github.com/rodolphe37/my-motion-studio — offline-first 2D/3D scene editor and export workflow; inspect maturity and license before reuse.
- HyperFrames: https://github.com/heygen-com/hyperframes — HTML-to-video pipeline designed for agent-authored compositions; audit current license and renderer fit before adoption.

## Research-to-upgrade backlog

| Research area | First candidates | What we must prove |
|---|---|---|
| Agent-native editing and undo | Beutl, OpenKatana, EffectCraft | Agent edits remain editable, reversible, and safe alongside human edits |
| Reference-video intelligence | OpenKatana | Correctly distinguish cuts, flashes, shot cadence, transition shape, motion and visual rhythm |
| Cinematic camera and staging | rudywizz-motion, OpenKatana, Three.js | Camera moves have spatial intent, continuity, and predictable framing |
| Procedural 2D/3D composition | EffectCraft, Beutl, Motion Canvas, Three.js | More expressive scenes without flattening or breaking our project format |
| Typography and multilingual shaping | Beutl, EffectCraft, Motion Canvas | Urdu/Arabic/Latin mixed-script layout remains correct, legible and stable |
| Compositing and shader depth | EffectCraft, OpenKatana, Beutl | Effects are deterministic, parameterized, antialiased and render-safe |
| Audio and sound design | Beutl, OpenKatana, rudywizz-motion | Dialogue/music/SFX mix is measurable, intentional and synchronized |
| Render performance and resilience | OpenKatana, EffectCraft | Faster renders with identical frames, bounded memory, resumability and clean failure recovery |
| Visual QA and regression | all candidates | Objective checks plus blinded human review show an actual improvement |

## Required evaluation record for every proposed upgrade

- Candidate repository, exact commit/tag, and date inspected.
- Capability being learned and the current Motion Graphics Master gap.
- Source files / algorithms studied.
- License and dependency audit, including required notices.
- Minimal prototype and reproducible command.
- Baseline and candidate output under the same brief, assets, resolution, frame rate, and hardware.
- Visual review: typography, composition, motion, transitions, 3D depth, sound, story continuity.
- Technical review: render determinism, runtime, memory, portability, Unicode, and error recovery.
- Decision: integrate / adapt concept only / defer / reject, with reasons.
- Regression tests and rollback notes.

## Continuous discovery cadence

At each meaningful upgrade cycle, search GitHub and relevant open-source communities for new or recently improved projects. Revisit this watchlist because projects evolve quickly. Prioritize repositories with active source changes, reproducible demos, clear licenses, tests, and capabilities directly relevant to our current bottleneck.

Do not promise that Motion Graphics Master is "the best" based on repository research alone. Make that claim only after repeatable, independent benchmark films demonstrate superior results across multiple briefs and visual styles.
