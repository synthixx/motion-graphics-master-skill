# Motion Graphics Master — Master Plan

**Plan ID:** MGM-ROADMAP-2026-12  
**Plan version:** 1.0  
**Working branch:** `train/round-1`  
**Protected baseline:** `main`  
**Owner / product authority:** Jawad Zaheer Kyani, Synthixx  
**Primary implementation agent:** Claude Code (or another coding agent following the handoff contract)  
**Purpose:** Make the existing Motion Graphics Master engine produce more distinctive, technically excellent, varied and reliable motion design without rebuilding or regressing its working video-production workflow.

## 1. Product north star

Motion Graphics Master is an autonomous motion-design production system, not merely a collection of animation snippets. Given a topic, script, voice-over, reference direction or footage, it should help an agent direct, design, build, render, inspect and revise a finished film.

The next development cycle is **craft and engine capability expansion**. Do not replace the established brief/story/script/shot/still/motion/sound/finish pipeline. Improve the visual result produced inside that pipeline.

A successful change must improve at least one measurable or inspectable outcome:
- stronger art direction and composition;
- more expressive, intentional motion;
- more sophisticated typography and text handling;
- convincing 2.5D/3D depth, camera, materials and lighting;
- more original transitions and visual effects;
- stronger character/object performance;
- greater visual variety across shots and across films;
- more reliable, deterministic rendering and quality assurance.

## 2. Non-negotiable constraints

1. **Preserve existing behaviour.** Do not remove, rename, or silently change working commands, public APIs, templates, styles, file formats, pipeline steps or the `legacy/storymotion/` system.
2. **No speculative rewrites.** Inspect the relevant source and callers before changing an engine primitive.
3. **No false capability claims.** Use the capability labels in `references/motion-craft.md`; NATIVE requires code evidence and a test.
4. **Deterministic and seek-safe.** A frame rendered directly at time/frame N must match the same frame rendered as part of a sequence. No uncontrolled randomness or wall-clock dependencies.
5. **Graceful fallback.** Respect machine capability and optional dependencies. A missing optional feature must not break the core workflow.
6. **No paid dependency by default.** Do not add a paid API, hosted service, subscription, or required cloud account.
7. **Asset and licence integrity.** Record source, licence, attribution, provenance and usage constraints. Never commit third-party reference footage or private user media.
8. **Originality.** Extract principles from references; do not reproduce another creator's exact composition, characters, brand assets, copy or shot sequence.
9. **Respect Urdu/Arabic and mixed scripts.** Test shaping, ligatures, bidi order, punctuation, numerals and line breaks. Never default to character-by-character animation for connected scripts.
10. **Keep the owner in control.** Work on this branch. Do not merge to `main`, publish a release, change licensing, or perform destructive migrations without owner approval.

## 3. Current baseline

The repository already contains a mature autonomous workflow and a bespoke film engine. Read the current source before proposing new abstractions.

Known engine surfaces documented in `references/motion-craft.md`:
- `film/parts.js`: shape/state handoffs, reveals, interface choreography, data/diagram elements, perspective and glass helpers.
- `film/stage.js`: 3D stage, slabs, printed surfaces, transmissive glass, pose/camera/depth and lighting.
- `film/sounds.py`, `film/mix.py`, `scripts/mix_check.py`: sound placement and mix checks.
- `legacy/storymotion/`: preserve intact.

The existing pipeline and its exact command contracts are defined in `SKILL.md`, `film/start.py`, `scripts/`, `references/` and `docs/guides/`. Treat those files as source of truth. The README documents user-facing claims and limitations; update it only when implementation evidence supports a claim.

Current known pain points to investigate, not assume fixed:
- generic or repetitive visual language;
- flat-looking scenes and insufficient depth;
- typography animation that reveals letters inappropriately or damages reading;
- overlapping UI/text and weak composition;
- limited character performance and expressive object animation;
- insufficient technique-level implementation recipes and visual regression tests.

## 4. Workstreams and deliverables

### WS-0 — Repository truth and safety
- Map the complete directory tree and identify entry points, public contracts, tests, generated files and legacy boundaries.
- Record the baseline commit and working tree.
- Run existing tests before changing code where practical.
- Build a capability matrix: feature, source file/function, callers, test evidence, limitations, status.
- Deliver: `docs/continuation/ARCHITECTURE_MAP.md`, baseline test report and risk list.

### WS-1 — Visual direction and reference-learning system
- Turn reference studies into evidence-based technique inventories, not vague style adjectives.
- One reference may yield many techniques: typography, composition, camera, lighting, material, transitions, character, sound and story.
- Record timestamps, visible evidence, confidence, mechanism, implementation recipe and originality boundary.
- Keep user reference footage private. Clearly label WATCHED, FRAME-INSPECTED, DESCRIPTION-ONLY or UNAVAILABLE.
- Deliver: reusable reference taxonomy, validated schemas, examples and a reliable study-to-profile workflow.

### WS-2 — Typography and graphic design
Investigate and, where justified, implement:
- per-glyph timing with word/phrase grouping;
- 2.5D/3D glyph transforms and controlled extrusion;
- optical kerning, baseline and line-layout controls;
- text masks, path reveals, kinetic hierarchy and responsive reflow;
- multilingual shaping, RTL and mixed-script handling.
Acceptance: no glyph collision, no unreadable short holds, correct script shaping, deterministic frame output, tests for long/short strings and multiple aspect ratios.

### WS-3 — 2.5D/3D stage, camera, materials and light
Investigate:
- camera choreography and focus pulls;
- layered depth and parallax with clear perspective limits;
- bevels, edge treatment, roughness/metalness/transmission and material response;
- key/fill/rim lighting, contact shadows and reflections;
- product/object construction beyond the current slab primitives, only where a reusable abstraction is justified.
Acceptance: representative render fixtures; no clipping/flicker/NaNs; visual comparison at full resolution; honest GPU/CPU cost and fallback.

### WS-4 — Character and object performance
Investigate:
- reusable 2D/2.5D character rigs or procedural performance;
- facial/pose/gesture timing where supported;
- object weight, anticipation, follow-through, secondary motion and contact;
- reusable motion systems instead of one-off hard-coded demonstrations.
Do not claim character rigging or simulation is supported until there is a real implementation and render test.

### WS-5 — Transitions, VFX and procedural systems
Investigate:
- match transitions with geometric continuity;
- camera/portal/zoom-through transitions;
- controlled particle systems and deterministic procedural motion;
- morphing with explicit topology constraints;
- compositing, masks, distortion, trails, light and atmospheric effects.
Each effect must serve story meaning, not become decoration.

### WS-6 — Sound and temporal direction
- Make sound cues follow visible contact and motion.
- Validate sync, loudness and true peak; listen to rendered output when possible.
- Avoid generic whooshes and repetitive impact sounds.
- Keep voice intelligibility and pacing ahead of decorative sound.

### WS-7 — QA, benchmark and documentation
- Add small render fixtures for every new primitive.
- Test start, middle, end, boundaries, direct frame seeking and full sequence.
- Inspect stills and playback; numerical checks alone are insufficient.
- Build a benchmark matrix across typography, product, UI, diagrams, character, transitions and long-form scenes.
- Update README, SKILL and guides only after actual evidence.

## 5. Priority order

Use this order unless source inspection shows a dependency or safety reason to change it:
1. repository map and baseline;
2. fix test/workflow reliability;
3. strengthen technique taxonomy and handoff documentation;
4. typography and composition;
5. depth/camera/material/lighting;
6. transitions and procedural effects;
7. character/object performance;
8. cross-platform and full-film benchmarks.

Prioritize high leverage, reusable primitives over one-off effects. Do not implement every idea: assess user value, feasibility, performance, maintenance and testability first.

## 6. Definition of done for a feature

A feature is not done because code compiles or a prompt describes it. It is done only when:
- source implementation and API are documented;
- existing callers remain compatible;
- unit/schema checks pass;
- a representative scene renders;
- boundary and direct-seek frames are tested;
- visual output is inspected at full size and playback speed;
- performance and fallback are documented;
- limitations and capability label are accurate;
- relevant docs and changelog are updated;
- no unrelated pipeline or legacy regression is found.

## 7. Status reporting

Every work session updates `docs/continuation/STATUS.md` with:
- date and agent/model;
- branch and starting/ending commit;
- completed changes with paths;
- tests actually run and their exact results;
- tests not run and why;
- known failures/blockers;
- next 3 concrete tasks;
- any decision needing owner approval.

Never write “passed”, “verified”, “watched”, “rendered” or “tested” without the corresponding evidence.

## 8. Decision authority

The coding agent may make reversible, local implementation decisions consistent with this plan. Ask the owner before:
- changing the licence or ownership terms;
- deleting or replacing major systems;
- changing user-facing product promises;
- adding paid or mandatory external services;
- merging to main, tagging releases or publishing;
- introducing breaking changes to public APIs or project formats;
- committing private or third-party media.

## 9. Canonical documents

- `SKILL.md`: agent operating instructions and workflow.
- `references/motion-craft.md`: motion principles, engine mapping and quality gate.
- `references/style-profile.md`: reference-study and style-profile procedure.
- `skill-training/ROUND_1_RESEARCH.md`: research ledger and reference evidence.
- `docs/continuation/ARCHITECTURE_MAP.md`: implementation map and capability evidence.
- `docs/continuation/ROADMAP.md`: sequenced tasks and acceptance criteria.
- `docs/continuation/DECISIONS.md`: durable architectural decisions.
- `docs/continuation/STATUS.md`: latest verified state.
- `docs/continuation/AI_HANDOFF.md`: mandatory instructions for any future agent.
- `docs/continuation/CLAUDE_CONTINUATION_PROMPT.md`: copy/paste execution prompt.

If documents disagree, preserve code behaviour first, then follow this plan; record and resolve the discrepancy in DECISIONS.md rather than silently rewriting history.
