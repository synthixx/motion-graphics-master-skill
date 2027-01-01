# Phase 1 — Animation Intelligence R&D

Status: source audit and benchmark design recorded; no animation engine replacement or unverified craft rule promoted.

## Objective

Improve the quality, expressive range, physical credibility and repeatability of motion in Motion Graphics Master without narrowing its art direction or damaging the existing film pipeline.

This phase is about animation craft, not adding more effects. A motion system is better only when it helps a viewer understand an action, feel its weight or intention, follow the story, or experience a more memorable visual idea.

## 1A. External research and transfer decisions

The following projects were inspected as research inputs. Their complete workflows are not being installed into Synthixx.

| Research source | Useful technique to investigate | Boundary |
|---|---|---|
| [Awesome Video — motion reference](https://github.com/awesome-video-skills/awesome-video-skills/blob/main/skills/awesome-video/references/motion.md) | Action verbs before curves; easing by role; overlap; camera/depth reasoning; impact followed by a hold | Its numeric timing suggestions are examples, not universal timing laws |
| [Qiyas AI Skills — motion story director](https://github.com/qiyascc/ai-skills/tree/main/skills/motion-story-director) | Motion-story spines, hero continuity, beat-level direction and original visual metaphors | Do not turn example spines into reusable templates |
| [Motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) | Measured motion precedents, timing vocabulary and explicit limitations documentation | Treat its corpus measurements as hypotheses; its own documentation notes genre skew and incomplete validation |
| [Open Design — motion design](https://github.com/nexu-io/open-design/tree/main/skills/motion-design) | Beat maps, keyframe-first planning and reference-video observation | Its production runtime/host contract is not a reason to replace Synthixx's renderer |
| [LottieFiles motion design skill](https://github.com/LottieFiles/motion-design-skill) | Animation principles and timing/easing vocabulary | Primarily UI/micro-interaction scope; not a cinematic film workflow |

### Transfer method

For each borrowed idea:
1. Name the exact motion problem it solves.
2. Separate the source's visible result from its inferred implementation.
3. Re-express the technique using the existing Synthixx renderer.
4. Add a test that can falsify the hypothesis.
5. Compare rendered output with baseline before promoting it.

## Guardrails

- Preserve the existing `film/` renderer, Remotion workflow, `storymotion/`, templates, CLI, project format and existing motion helpers.
- Keep every animated frame a deterministic function of absolute time. No wall-clock animation state or unseeded per-frame randomness.
- Do not impose one easing curve, duration, FPS, transition, camera move or motion density on every genre.
- Do not label an easing curve a physical simulation. State whether a result is a designed approximation or a simulated response.
- Do not add a dependency or migrate a runtime unless a controlled render benchmark demonstrates a clear benefit.
- Do not promote a new rule from a code-only test. Rendered evidence and blind human review are required for creative claims.
- Existing approved user direction takes precedence over house defaults.

## 1. Baseline source audit

### Existing strengths confirmed in source

| Area | Existing foundation | Evidence |
|---|---|---|
| Determinism | Pure `draw(ctx, t)`, seeded hash, absolute-time helpers | `film/film.js`, `references/film-engine.md` |
| Motion vocabulary | Multiple curves, spring response, keyed tracks | `film/film.js` |
| Anticipation and weight | `anticipate()`, `WEIGHT.light/card/heavy` | `film/film.js` |
| Path choreography | Curved travel and staggered followers | `arc()`, `cascade()` |
| Camera and depth | Timed camera moves, layered depth, follow, scene joins | `camera()`, `layer()`, `follow()`, `join()` |
| Expressive control | Project motion identity, hierarchy, purpose, exceptions and shot notes | `references/motion-language.md` |
| Visual inspection | Sheets, frame strips, encoded-frame checks and human review | `references/film-engine.md`, benchmark workflow |
| Existing tests | Helper semantics, determinism-oriented choreography and rendered ground checks | `tests/test_motion.py` and related test suite |

### Gaps to test, not assumptions to encode

1. **Rendered craft coverage:** helper tests prove mathematical behaviour, not that the resulting movement reads as weight, intention or good choreography in a finished film.
2. **Secondary action and follow-through:** the current benchmark set tests physical responses and large formations, but a dedicated brief should isolate overlap, delayed secondary response, settling and staged action without turning every object into a spring.
3. **Velocity and contact readability:** test whether impacts, releases, changes of direction and handoffs read clearly at full speed and frame-by-frame. Do not assume a visually smooth curve is a convincing contact event.
4. **Motion hierarchy under complexity:** test whether the hero remains readable when supporting elements react, and whether the camera helps rather than competes.
5. **Genre transfer:** make sure expressive animation can vary across rigid, soft, fluid, typographic and abstract subjects without a single house motion signature taking over.
6. **Technical vs perceptual quality:** determinism, frame pacing, clipping and render stability are measurable; emotional impact, taste and perceived weight need human review.

These are benchmark questions. They are not claims that the renderer currently fails them.

## 2. Benchmark coverage

Existing briefs already cover important areas:
- `10-advanced-motion-physics.md`: one subject across soft, rigid and weightless environments; different damping responses; anticipation, impact, follow-through and velocity continuity.
- `14-formation-choreography.md`: deterministic population choreography, silhouette, coherent group movement and scalable rendering.
- `11-stillness-and-restraint.md`: intentional holds and the right not to move.
- `12-shader-optics-and-loop-integrity.md` and `13-procedural-material-world.md`: shader/material/camera craft.

New brief `17-expressive-choreography-and-secondary-action.md` fills a narrower gap: readable primary action, supporting reactions, overlapping timing, follow-through and purposeful camera staging across different motion characters.

## 3. Evaluation protocol

### Arms

- Baseline: current `main` skill.
- Candidate: phase-1 changes on a separate branch or isolated skill copy.
- No-skill control: include when testing whether a prompt-level improvement is genuinely attributable to the skill.

### Repeatability

- At least three independent attempts per arm for each selected brief.
- Same model, model effort, environment, source assets, output settings and time/tool budget.
- Fresh session per attempt; randomized and anonymous review order.
- Record generation time and technical failures.
- Keep all source plans, render settings, logs, frame sheets and final encoded files.

### Diagnostic dimensions (score separately from overall preference)

1. Action readability and staging.
2. Motion character and material appropriateness.
3. Weight, anticipation and impact credibility.
4. Secondary action, overlap and follow-through.
5. Path design and spatial continuity.
6. Timing, rhythm and intentional stillness.
7. Camera support and focal stability.
8. Frame integrity, determinism and technical finish.
9. Originality and fit to the brief.

Use the existing 1–5 reviewer anchors in `benchmark/README.md`. Every score needs a timestamp/frame and a reason. Do not collapse dimensions into one weighted score. A reviewer must watch the complete encoded film at normal speed, with sound when present.

### Technical checks

- Render selected frames out of order and compare decoded pixels to the same frames from a sequential render.
- Check frame count, duration, dimensions, FPS and decode integrity.
- Inspect contact/impact/transition strips for pops, one-frame discontinuities, clipping and layer-order errors.
- Run existing motion, smoothness, layout, fill, depth and release gates where applicable; do not apply genre-specific thresholds outside their calibrated genre.
- Record render time and resource cost; do not optimize away quality without a visible comparison.

## 4. Candidate research directions

These are hypotheses to test, not instructions to install wholesale:

- **Action-first choreography:** name the verb and cause before selecting an easing curve.
- **Material response:** choose different response behaviour for rigid, elastic, fluid, soft and typographic subjects.
- **Primary/secondary separation:** make the hero action readable first; add delayed reaction, drag, recoil or settle only when it clarifies the action.
- **Velocity-aware transitions:** preserve or deliberately break velocity across a handoff, and make the choice visible in the plan.
- **Pose and silhouette readability:** inspect key poses at the actual delivery size, not only in code or enlarged stills.
- **Camera as staging:** use camera movement to reveal scale or relationship, not to disguise weak object animation.
- **Intentional restraint:** permit held poses and silence in movement when they improve comprehension or emotional landing.

Do not introduce a new physics engine, animation library, collision solver or large helper abstraction until a concrete brief demonstrates a limitation in the current implementation.

## 5. Phase-1 work sequence

### 1A — Source audit
Completed for the current core motion helpers, motion-language guidance, film engine and existing animation tests.

### 1B — Benchmark design
Completed by adding brief 17 and linking it from the benchmark index. Existing briefs 10, 11, 12, 13 and 14 remain part of the coverage.

### 1C — Render baseline
Pending. Produce baseline renders for briefs 10, 14 and 17. Do not call this phase complete until the encoded outputs and technical evidence exist.

### 1D — Candidate experiments
Pending. Run one isolated candidate at a time:
- choreography/secondary-action planning;
- material-specific motion response;
- velocity continuity and contact staging;
- camera/focal hierarchy.

Retain only candidates with a repeatable perceptual improvement and no material technical regression.

### 1E — Integration
Pending. Integrate the smallest winning changes into existing references/helpers/tests. Keep experimental techniques optional when they are genre- or material-specific.

## Exit criteria

Phase 1 is complete only when:
- Baseline and candidate renders exist for the selected briefs.
- At least three attempts per arm have been reviewed blind.
- Technical determinism and export integrity are verified.
- Human reviewers can point to specific frames/timestamps supporting the preference.
- No regression is introduced to existing workflow tests.
- The winning changes are documented with evidence, limitations and rollback notes.

Until these conditions are met, report Phase 1 as research/benchmark design or in progress—not as a proven animation-quality upgrade.
