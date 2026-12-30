# Execution Roadmap

This is a living, evidence-based task board. Update checkboxes only when the work is actually completed and verified.

## P0 — Handoff and repository integrity
- [ ] Confirm branch/head and create a complete architecture map from source, not assumptions.
- [ ] Inventory all top-level folders, runtime entry points, scripts, tests, schemas, fixtures and legacy boundaries.
- [ ] Verify every workflow command and CLI flag used in GitHub Actions.
- [ ] Run existing self-checks and record exact output.
- [ ] Add a newcomer quick-start that works from a clean clone.

## P1 — Technique-learning foundation
- [x] Extend reference grammar to support multiple techniques per reference.
- [x] Add technique validation and Markdown export.
- [x] Add synthetic multi-technique fixture.
- [ ] Add category taxonomy and controlled vocabulary for composition, typography, 2D, 3D, character, UI, transitions, camera, materials/light, VFX, sound and narrative.
- [ ] Add a reusable technique implementation record with evidence, mechanism, engine mapping, acceptance test and originality boundary.
- [ ] Make reference-study outputs link to technique inventory and shot grammar without conflating observation and interpretation.
- [ ] Add reference evidence status and source access status to every user-provided reference.

## P2 — Engine capability map
- [ ] Trace every documented `film/parts.js` helper to implementation and call sites.
- [ ] Map `film/stage.js` geometry, materials, camera, light, focus and render lifecycle.
- [ ] Map renderer entry points, composition/timeline model, asset loading and audio pipeline.
- [ ] Inventory tests and fixtures; identify untested public helpers.
- [ ] Build a risk/compatibility table for proposed changes.

## P3 — High-value visual primitives
- [ ] Typography: inspect shaping/layout and current glyph animation APIs; build a per-glyph transform proof only if absent.
- [ ] Composition: define measurable safe margins, hierarchy and overlap checks; add visual fixtures.
- [ ] Camera/depth: prove camera movement, parallax, focus and occlusion with a minimal scene.
- [ ] Materials/light: create a compact material/lighting gallery fixture using existing stage APIs.
- [ ] Transitions: implement one reusable match-handoff primitive with deterministic tests if no equivalent exists.
- [ ] Procedural effects: build deterministic particles or trails only after profiling and defining a stable seed model.
- [ ] Character/object performance: document the actual rig/simulation gap before selecting a reusable architecture.

## P4 — Visual QA and benchmark
- [ ] Add a render-fixture catalogue with representative frames and expected properties.
- [ ] Test direct frame seeking versus sequential rendering.
- [ ] Add overlap, clipping, safe-area and typography checks where reliable.
- [ ] Establish visual scoring rubric and reviewer notes per render.
- [ ] Benchmark on a modest CPU-only machine and a GPU-equipped machine where available.
- [ ] Record known platform/browser limitations.

## P5 — Documentation and release readiness
- [ ] Update SKILL.md only after feature contracts and test evidence exist.
- [ ] Update README claims to match verified capabilities.
- [ ] Update platform compatibility and install docs if dependencies change.
- [ ] Run full repository checks and review diff for accidental regressions.
- [ ] Prepare release notes; do not publish or merge without owner approval.

## Priority rule

When choosing the next task, pick the highest-priority unchecked item that is not blocked and has a clear test. If a task is too broad, split it into a small file-level change with an acceptance test. Do not skip foundational inspection to rush into flashy effects.
