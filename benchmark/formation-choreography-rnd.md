# Formation choreography R&D

Status: isolated helper prototype added; not integrated into the production renderer.

The prototype exposes seeded, absolute-frame formation layouts and staggered interpolation. Its self-check is intended to verify deterministic seeking, stable population, endpoint arrival and invalid-input rejection. It does not claim a physically simulated particle system or creative-quality improvement.

Technical validation: the isolated R&D workflow completed successfully in run [#2](https://github.com/synthixx/motion-graphics-master-skill/actions/runs/53188162151). Typecheck, deterministic math self-check, browser setup, Remotion MP4 render and evidence upload all passed. The uploaded fixture is technical evidence only; it is not a subject-authored creative benchmark and has not been human-rated.

The workflow is being strengthened to assert exact render metadata and compare repeated out-of-order still-frame hashes. Those strengthened checks passed in run [53189493538](https://github.com/synthixx/motion-graphics-master-skill/actions/runs/53189493538): exact 480×270 dimensions, 60 fps, 10-second duration, plus byte-identical frame-90 PNG hashes when rendered before and after another frame.

Still blocked: generate matched subject-authored films for briefs 10, 14 and 17; complete the 27-film blind comparison; and obtain human timestamped review. Do not integrate into the production renderer until those gates pass.


## Existing-kit overlap audit

Before considering integration, the current production kit was inspected:

- `assets/kit/moves/ParticlesForm.tsx` already creates large seeded particle populations and morphs between point sets.
- `assets/kit/fx.tsx` already provides `scatterPoints`, `textPoints`, `pathPoints` and a canvas `Swarm` renderer with per-particle stagger and frame-based noise.
- `assets/kit/motion-spec.ts` already evaluates deterministic scalar/vector/colour tracks and cubic Bezier paths.
- `assets/kit/spring-motion.ts` already implements analytic under-, critical- and over-damped spring responses.
- `assets/kit/moves/ScatterAssemble.tsx` is a typography-specific scatter/assemble treatment; it is not a general formation director.

**Decision:** keep the new helper isolated. Its narrow additive contribution is explicit ring/grid point layouts plus a small, browser-free deterministic self-check. It does not replace the existing swarm, motion-spec or spring systems, and it does not yet satisfy Brief 14's complete creative requirements (subject-owned metaphor, cause, camera/depth staging, intentional negative space, performance report and human review). Do not wire it into `ParticlesForm` or the production renderer merely to make the prototype look integrated.

## Current CI evidence

- Earlier technical fixture run: [53188162151](https://github.com/synthixx/motion-graphics-master-skill/actions/runs/53188162151) — successful typecheck, deterministic math self-check, browser setup, MP4 render and artifact upload.
- Strengthened validation run: [53189493538](https://github.com/synthixx/motion-graphics-master-skill/actions/runs/53189493538) — includes explicit 480×270 / 60 fps / 10-second metadata assertions and repeated out-of-order frame-90 image hash comparison. Its final result must be checked before marking those new assertions passed.
