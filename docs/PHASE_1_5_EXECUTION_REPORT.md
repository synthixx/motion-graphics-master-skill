# Phase 1–5 execution report

**Date:** 2027-01-02  
**Repository:** `synthixx/motion-graphics-master-skill`  
**Candidate branch:** `r-and-d/phase-2-5-motion-benchmark`  
**Pull request:** [#27](https://github.com/synthixx/motion-graphics-master-skill/pull/27)  
**Baseline:** `main` at `07148f35b19682295e4f97738749e6004b545ec0`

This report separates code and CI evidence from creative-quality evidence. A technical pass is not a claim that a film is better.

## Phase 1 — Baseline and preservation

- Verified the current main baseline and its regression workflow.
- Main regression run #338 completed successfully: `remotion-worlds-smoke` and `python-selfchecks` both passed.
- Candidate work is isolated on a branch. No changes were made to `SKILL.md`, `storymotion/`, existing templates, or the production renderer.

**Status:** complete for the baseline/preservation gate.

## Phase 2 — Isolated capability prototype

Added `assets/kit/formation-choreography.ts` with:
- deterministic seeded formation hashing;
- centered ring and grid layouts;
- absolute-frame staggered transitions;
- input validation and a browser-free self-check.

Added a separate Remotion technical composition. This is a fixture for the helper, not a creative film and not a production integration.

**Status:** prototype implemented; production integration intentionally not approved.

## Phase 3 — Technical validation

- R&D run [53188162151](https://github.com/synthixx/motion-graphics-master-skill/actions/runs/53188162151) passed typecheck, deterministic math self-check, browser setup, Remotion render and artifact upload.
- Strengthened R&D run [53189493538](https://github.com/synthixx/motion-graphics-master-skill/actions/runs/53189493538) passed exact 480×270 output, 60 fps, 10-second duration assertions and byte-identical repeated frame-90 PNG hashes after an out-of-order frame render.
- Technical evidence artifact was uploaded by CI.

**Status:** technical fixture and frame-seek determinism checks passed.

## Phase 4 — Existing-kit overlap and benchmark design

Inspected the production motion primitives before considering adoption:
- `ParticlesForm.tsx` and `fx.tsx` already provide large seeded particle populations, shape point sampling and a frame-driven swarm.
- `motion-spec.ts` already provides deterministic property tracks and cubic Bezier paths.
- `spring-motion.ts` already provides analytic under-, critical- and over-damped responses.
- The candidate helper therefore remains a narrow layout utility, not a replacement for these systems.

Added the matched 10/14/17 benchmark protocol: 3 briefs × 3 arms (`none`, `old`, `new`) × 3 attempts = 27 films, with fixed inputs, raw logs, technical metadata, blind labels and human timestamped review. Existing source-level audits for media, sound, taste and Bloodmotion remain recorded in `docs/PARALLEL_CAPABILITY_UPGRADE_PROGRAM.md`.

**Status:** source/overlap audit and protocol documented; full five-track prototype validation is not complete.

## Phase 5 — Creative proof and promotion gate

The following have **not** been completed and are not represented as complete:
- 27 matched subject-authored films;
- baseline/candidate/no-skill comparisons on briefs 10, 14 and 17;
- human full-speed review with timestamped reasons;
- evidence that the candidate wins without losing to the no-skill control;
- production promotion or merge.

These require fresh runs in the target agent/model environment and a real human reviewer. GitHub CI cannot generate the target model's creative output or honestly certify human taste. The correct status is **HUMAN REVIEW REQUIRED / TARGET MODEL RUNNER REQUIRED**.

## Decision

Keep PR #27 as a draft R&D change. Do not merge it into `main` or wire the helper into the production renderer until the creative benchmark and human review gates pass. The existing production skill remains the baseline and is not replaced by this prototype.

## Links

- [Main regression run #338](https://github.com/synthixx/motion-graphics-master-skill/actions/runs/53188162156)
- [R&D technical run](https://github.com/synthixx/motion-graphics-master-skill/actions/runs/53188162151)
- [Strengthened frame-determinism run](https://github.com/synthixx/motion-graphics-master-skill/actions/runs/53189493538)
- [Draft PR #27](https://github.com/synthixx/motion-graphics-master-skill/pull/27)
