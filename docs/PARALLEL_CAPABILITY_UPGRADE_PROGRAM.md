# Parallel Capability Upgrade Program

**Owner:** Synthixx Motion Graphics Master
**Updated:** 2027-01-01
**Status:** parallel R&D and isolated implementation; no renderer migration approved

## Mission

Advance the existing Motion Graphics Master across animation intelligence, media selection, sound design, creative taste, and Bloodmotion research in parallel. Work should continue across tracks without waiting for another track to finish. Shared interfaces and regression gates are coordinated centrally; integration happens after isolated work has enough evidence.

This is an execution plan, not a claim that all tracks are already complete.

## Non-negotiable preservation contract

- Keep the current Remotion/film renderer, `storymotion/`, templates, CLI, project formats, and working production pipeline intact.
- Do not replace or rewrite working systems to resemble an external repository.
- New engines and workflows begin as isolated prototypes/adapters. They must not become mandatory dependencies.
- Preserve deterministic absolute-time rendering, existing export behaviour, and backward compatibility.
- Check source revision, licence, dependency licences, asset rights, hardware requirements and maintenance before reuse.
- Separate code correctness, render validity, automated quality signals and human creative preference.
- Never invent benchmark evidence. Mark unavailable local runs `NOT RUN` and human review as `HUMAN REVIEW REQUIRED`.
- User-approved project direction outranks generic taste rules. No one visual style, pacing, palette, transition or motion signature is universal.

## Parallel workstreams

### Track A — Animation intelligence

**Primary sources:** Awesome Video Skills motion reference; Qiyas Motion Story Director; Motionmaxxing; Open Design motion design; LottieFiles motion skill; existing Synthixx animation engine.

**Existing foundation:** deterministic absolute-time motion, easing/spring/keyed tracks, anticipation and weight helpers, arc/cascade choreography, camera/depth/follow, motion identity and visual benchmark briefs 10–17.

**Work in parallel:**
1. Finish baseline/candidate benchmark harness for briefs 10, 14 and 17.
2. Build isolated choreography experiments for primary action, anticipation, secondary response, overlap and settle.
3. Build material-specific response experiments (rigid, soft, fluid, elastic, typographic) without forcing a generic spring.
4. Test contact, handoff and velocity continuity.
5. Test camera/focal hierarchy and genre transfer.
6. Keep candidate helpers opt-in until paired renders demonstrate improvement.

**Exit evidence:** three independent baseline/candidate attempts per selected brief, deterministic technical checks, blind review with timestamped reasons, and no regressions.

### Track B — Media intelligence and picker

**Primary source:** [EditAtlas/skills](https://github.com/EditAtlas/skills), with existing Synthixx `scripts/media.py`, `media.json` rights manifest and project media workflow as the baseline.

**Existing foundation:** Openverse/NASA/Pexels search, candidate list/contact sheet, download, asset route, licence metadata, credits and delivery checks.

**Work in parallel:**
1. Inspect EditAtlas MediaPicker source and its actual selection workflow, schemas, provider handling and human approval points.
2. Compare it with Synthixx media.py; do not duplicate existing search/download/rights functions.
3. Design a relevance score that separates subject match, shot role, framing, aspect ratio, resolution, motion suitability, continuity and licence confidence.
4. Add an explicit shortlist/selection stage; never silently download or replace approved assets.
5. Improve contact-sheet review and explain why each candidate fits a shot.
6. Test rights edge cases: unknown terms, attribution, NC/ND, missing credit, stale URLs, generated media provenance and commercial-use restrictions.
7. Evaluate video, still, audio and user-supplied assets separately; do not treat one provider's terms as another's.

**Exit evidence:** reproducible candidate ranking tests, licence/manifest regression tests, reviewable contact sheets, and no loss of existing media.py commands or rights checks.

### Track C — Sound design intelligence

**Primary sources:** [EditAtlas/skills](https://github.com/EditAtlas/skills), [Qiyas AI Skills](https://github.com/qiyascc/ai-skills), existing `references/sound.md`, `scripts/audio_assets.py`, `sound_check.py`, `mix_check.py`, `music_ab.py` and compiled sound-event support.

**Existing foundation:** voice-first timing, word alignment, licensed/recorded SFX library, CC0 music manifest, event-frame SFX, voice-aware music, loudness/true-peak checks and asset rights.

**Work in parallel:**
1. Inspect source-level sound-design skills and compare actual decision steps with the existing sound workflow.
2. Build a sound-event taxonomy by physical action, material, scale, emotional function and visual contact.
3. Improve selection by intent and sync point, not keyword match alone.
4. Test transient timing, pre-contact offsets, tails, masking, same-frame collisions, bus separation and chunk-boundary continuity.
5. Add music audition/rhythm alternatives without forcing every visual beat to a beat grid.
6. Keep silence, no-SFX and sparse sound as valid creative choices.
7. Verify source licences and record provenance in media.json.

**Exit evidence:** sync and mix tests, rights checks, controlled sound A/B renders and human listening review. Loudness compliance alone is not a sound-design win.

### Track D — Taste, art direction and creative critique

**Primary sources:** [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill), Qiyas taste-genome / motion-story-director, existing `references/taste.md`, `references/motion-language.md`, `taste/verdicts.md`, critic and learning systems.

**Existing foundation:** anti-template diagnostics, project style profiles, visual references, independent critique protocol, score evidence and candidate craft-learning ledger.

**Work in parallel:**
1. Inspect taste-skill source and distinguish its useful decision process from product/UI-specific assumptions.
2. Compare concept divergence, reference analysis, art direction, composition, typography, palette, materials, lighting, camera and review stages.
3. Strengthen direction generation so concepts differ in visual idea and spatial logic, not only colour or props.
4. Add subject/genre-aware taste checks and exceptions; never enforce a single house look across unrelated briefs.
5. Connect critic observations to candidate craft learnings without automatic self-modification.
6. Test at phone size, delivery size and full resolution; review complete encoded films.
7. Record explicit owner preferences as project-scoped constraints, not universal rules.

**Exit evidence:** distinct creative directions, timestamped blind reviews, reduced repeated failure patterns, and no automatic edits to production guidance.

### Track E — Bloodmotion feasibility and adapter research

**Primary source:** [bikinmotion/bloodmotion](https://github.com/bikinmotion/bloodmotion), an HTML-to-video engine written in Blood language and described by its repository as browserless.

**Current decision:** research and isolate; no replacement, dependency or production migration approved.

**Work in parallel:**
1. Inspect README, language/runtime, renderer, scene model, asset loading, animation/timeline, fonts, compositing, audio, export and test suites.
2. Record exact branch/commit, maturity, supported OS/architectures, build requirements, licensing and transitive dependencies.
3. Render a small representative fixture in its own environment if feasible.
4. Compare output fidelity, determinism, typography, transparency, compositing, audio, render time, memory, failure recovery and install complexity against the current Remotion path.
5. Identify whether any narrow capability can be adapted through an optional renderer adapter or asset-generation boundary.
6. Keep all experiments outside production and do not translate the whole skill into Blood language.
7. Reject adoption if the capability is not clearly better or introduces unacceptable portability/maintenance cost.

**Exit evidence:** reproducible proof, side-by-side render, dependency/licence audit, compatibility matrix and a written adopt/adapt/reject decision. A promising README is not sufficient.

## Shared infrastructure work

These items run alongside the five tracks:

- Maintain one evidence register with source URL, exact revision, licence, inspected files, hypothesis, test, outcome and rollback.
- Extend the existing benchmark library only when a new brief isolates a real coverage gap.
- Keep deterministic render fixtures and CI smoke tests independent from creative benchmark claims.
- Keep the craft-learning ledger as a proposal system; never auto-write accepted lessons into `SKILL.md`.
- Use a shared review rubric but retain separate dimensions; do not collapse everything into one score.
- Capture failed attempts with exact command, environment, last successful state, error and smallest discriminating next check.

## Parallel schedule and integration order

Tracks A–E begin and progress concurrently. The following is a coordination order, not a serial dependency chain:

| Window | Animation | Media | Sound | Taste | Bloodmotion |
|---|---|---|---|---|---|
| R&D | Baseline + motion hypotheses | Source audit + picker gap map | Source audit + event taxonomy | Source audit + taste gap map | Runtime/source/licence audit |
| Prototype | Choreography and material experiments | Ranking/contact-sheet prototype | Intent/sync selection prototype | Direction-divergence and critique prototype | Isolated render fixture |
| Validation | Paired motion renders | Candidate/rights regression suite | A/B listening and mix suite | Blind review and phone-size checks | Side-by-side engine comparison |
| Integration | Promote proven helpers only | Additive media workflow only | Additive sound workflow only | Evidence-led guidance/ledger only | Optional adapter only if it wins |

### Integration sequence

1. Freeze the current main branch as the comparison baseline for each test batch.
2. Finish isolated prototypes across all tracks; do not block one track on another.
3. Run each track's technical and creative checks independently.
4. Identify shared interface changes and resolve conflicts in a separate integration branch.
5. Merge the smallest proven changes with regression tests and rollback notes.
6. Re-run full CI and existing benchmark gates.
7. Keep unproven or environment-blocked work in the final build backlog with exact commands and prerequisites.

## Final build backlog format

Every remaining item must include:
- track and capability;
- exact current limitation;
- proposed implementation and affected files;
- dependencies and licence implications;
- build steps and environment prerequisites;
- automated tests and expected output;
- render/listening/human review evidence required;
- rollback strategy;
- status: `READY TO BUILD`, `BLOCKED BY ENVIRONMENT`, `HUMAN REVIEW REQUIRED`, or `REJECTED`.

At the end of the program, consolidate only the still-open items into one sequenced final build plan. Do not silently drop them or claim completion while any exit evidence is missing.

## Current known status at plan creation

- Animation source audit, research references and benchmark brief 17 are recorded; recent GitHub Actions runs for those changes passed. Creative baseline/candidate films and blind review remain open.
- Media and sound infrastructure already exists in Synthixx. Their current commands and rights checks must be preserved while the external skills are compared.
- Taste guidance and independent critique already exist. Research must improve originality and decision quality rather than adding more generic rules.
- Bloodmotion is a research candidate only. Compatibility and comparative output have not yet been established.
- The craft-learning utility exists in the repository; its tests, package inclusion and full lifecycle must be verified before calling that track complete.
