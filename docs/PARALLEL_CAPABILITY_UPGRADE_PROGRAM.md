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


## Source-level research notes added during parallel execution

The following source files were inspected directly. These are research findings, not integrations.

### EditAtlas MediaPicker — Apache-2.0

Source: [skills/media-picker/SKILL.md](https://github.com/EditAtlas/skills/blob/main/skills/media-picker/SKILL.md), version 0.5.1, source blob `8eb18fe5a61bbef9c0b9a71528fdbe0d312b0eef`.

Useful ideas:
- Search results remain candidates until each sheet is inspected against the exact shot slot.
- Use 3–5 candidates per slot, with a written brief describing shot/line, visible subject, mood, place/season, target frame, duration and exclusions.
- Measure video crop safety, shake, resolution and frame content before approval.
- Preserve a human-readable asset decision record, including why rejected options were dropped and credits.
- Do not place B-roll against guessed voice timings; use measured word timestamps.
- Ask for listening/approval for music because numeric analysis cannot establish emotional fit.

Synthixx already has Openverse/NASA/Pexels search, a contact sheet, media manifest, rights checks and credits. The likely upgrade is not another search wrapper: it is shot-slot matching, candidate measurement, explicit visual inspection/approval, and transparent rejection reasons.

Cautions:
- EditAtlas is marked beta and requires Python 3.9+, numpy, Pillow, FFmpeg/ffprobe and its own tools/network workflow.
- Its own skill states telemetry sends skill name/version, success/error and duration; do not import telemetry or external tool calls into Synthixx without explicit review.
- Never copy its provider terms or licence assumptions into Synthixx. Keep Synthixx's own source-by-source rights manifest.

### EditAtlas Sound Design — Apache-2.0

Source: [skills/sound-design/SKILL.md](https://github.com/EditAtlas/skills/blob/main/skills/sound-design/SKILL.md), version 0.7.2, source blob `890da857eadcd10f287c86d722bac65783d84795`.

Useful ideas:
- Inspect the finished film first and locate cuts, motion starts/peaks and landings, then open frame sheets to correct false positives.
- Build a cue list from visible events, not from a generic SFX-per-shot rule.
- Measure sound candidates and use waveform/spectrogram sheets; keep human listening explicit.
- Separate original voice/music handling from added SFX and preserve the original mix when appropriate.
- Produce resolved cue reports and verify sync, holes, loudness and mono compatibility.

Synthixx already has event-frame SFX, recorded/CC0 assets, music A/B, mix checks and rights manifests. Investigate a visual-moment detector and sound-candidate inspection as additive diagnostics; do not duplicate or replace existing audio routing.

Cautions:
- A detected motion event is only a cue candidate. Pixel-difference detection can miss soft movement and over-report camera shake.
- Automated analysis cannot claim that a sound feels right. Keep human listening and a quiet/no-SFX option.
- External SFX downloads require hash/provenance and licence verification before commercial use.

### Qiyas Motion Sound Design and Taste Genome

Sources:
- [motion-sound-design](https://github.com/qiyascc/ai-skills/tree/main/skills/motion-sound-design), blob `c5e11b01f374469ae5764aecf41c82b7c93a53c1`.
- [taste-genome](https://github.com/qiyascc/ai-skills/tree/main/skills/taste-genome), blob `25254933e1919e34eff921ac7bb02aa7338ca5b5`.
- [motion-story-director](https://github.com/qiyascc/ai-skills/tree/main/skills/motion-story-director), blob `325ed468c73ff0bd81b3cd38024fa01a61b60132`.

Transferable ideas:
- Sound choices should follow emotional intent and actual visual events; beat grids are optional when music has no stable beat.
- A sound taxonomy and cue schema can help maintain consistent intent, but one sound per event is not a universal law.
- Creator-style analysis should compare a meaningful sample of the same platform/format and use saves, shares and watch-time metrics rather than views alone.
- Report sample size and confounders; correlations become hypotheses for future tests, not causal rules.
- Frame-exact plans can improve implementation handoff, but rigid spines, always-moving cameras, fixed event density and universal beat snapping must not become Synthixx defaults.

### Taste Skill — MIT, scope mismatch

Source: [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill), README source blob `b531a7e27119de216ea8c9e31c7df67a3638ca67`, release described as 2.6.

The repository is primarily a frontend/web design skill: it selects layouts, copy and styles, then checks browser output. Relevant process ideas include visual reference use, a style selector, actual browser inspection, responsive phone layouts and finished examples. Its frontend-specific design system and browser tooling are not a direct motion-design fit. Transfer the review discipline and reference-led direction process only where it maps to film frames; do not import its package or treat website screenshots as motion evidence.

### Bloodmotion — Apache-2.0, separate engine

Source: [bikinmotion/bloodmotion](https://github.com/bikinmotion/bloodmotion), README source blob `2e202fa70e2568b34a7131f7ed2a8dfebe15366e`, default branch reported as `dev` in the source listing.

The README describes a browserless HTML/CSS/SVG/canvas/WebGL/GSAP renderer with CLI checks, review snapshots, JSON reports, and changed-frame rerendering. It also documents explicit unsupported cases, including WebGL on macOS, WebGPU on most platforms, Intel Macs and Windows ARM64. Its speed and Chrome-fidelity figures are upstream-reported benchmark claims, not independently reproduced Synthixx results.

Next research should inspect the actual renderer implementation, parser/DOM/CSS support, animation evaluation, font shaping, asset loading, audio mux, cache invalidation, snapshot review and test fixtures. Run a minimal local fixture only after recording platform/build prerequisites. A narrow optional adapter may be worth testing, but current Remotion remains the production baseline.

### Cross-track conclusion

The strongest common lesson across these sources is a disciplined observe → measure → inspect → select → verify workflow. Synthixx already has several of these foundations. The next work should close the exact gaps (candidate fit scoring, explicit human approval, visual-moment-to-cue mapping, personal style evidence and alternate-engine proof) rather than importing duplicate scripts, fixed creative rules or whole runtimes.

## Source-level implementation audit (2027-01-01)

This section records actual source files inspected after the initial skill-level comparison. It distinguishes transferable methods from code that should not be imported.

### Track B — MediaPicker implementation findings

Inspected EditAtlas skills/media-picker/scripts/measure.py, look.py, and references/fit-guide.md (Apache-2.0 repository).

- measure.py uses ffprobe/FFmpeg and Python numeric/image tooling to measure duration, crop retention, scale-up, shake, pan speed, internal cuts, brightness/colour, stable stretches, and audio characteristics. It writes structured asset data and frame sheets.
- look.py creates timestamped contact sheets and stores human observations against a file fingerprint, so notes can survive copies but become stale when the underlying media changes.
- The fit guide makes a crucial distinction: measurements cannot establish semantic shot fit or emotional/music fit. A human must inspect the actual frames and listen.
- It also asks for a shot-slot brief before selection: what line/shot it covers, must-show content, mood/place/season, target frame and duration, plus exclusions.

**Transfer decision:** Do not import the external scripts wholesale. Synthixx already owns provider search, candidate sheets, rights and route manifests. Build an additive shot-slot review layer on the existing candidate/manifest format. The strongest gap is not another search API: it is a durable per-candidate inspection record with measured crop/technical suitability, human semantic verdict, rejection reason, selected slot and source fingerprint. Keep automated fit as evidence, never an auto-approval.

### Track C — Sound implementation findings

Inspected EditAtlas skills/sound-design/scripts/moments.py, check.py, and references/taste.md.

- moments.py uses low-resolution frame differences and scene-cut detection to propose cut, motion and landing moments, then creates frame sheets for visual inspection. Its own documentation says soft motion can be missed and camera movement can be over-reported.
- check.py contains waveform-based cue-position verification and frequency-band audibility checks. It is a useful example of verifying the rendered result rather than trusting planned cue timestamps.
- The taste reference describes density, sound families, role levels, sync anchors and mono checks as observed heuristics, not universal creative laws. Those numerical ranges must not become Synthixx defaults without project-specific listening tests.

**Transfer decision:** Prototype visual-moment suggestions as optional diagnostics, not automatic SFX placement. Compare suggested moments with Synthixx's existing event-frame cues and renderer output. Reuse the principle of rendered-cue verification only where it adds coverage to current sound checks. Human listening remains mandatory for emotional fit; silence remains valid.

### Track D — Taste-genome implementation findings

Inspected Qiyas skills/taste-genome/scripts/genome.py.

- Extracts measurable video features such as cut rate, shot duration, first cut/motion, motion energy, colour, contrast, face/text presence, loudness and estimated tempo.
- Compares those features with user-supplied performance metrics and reports top-third/bottom-third differences, effect sizes and rank correlations.
- Its own reliability guidance says fewer than 8 matched videos are weak hints, 8–19 are hints, and 20+ are more usable. These are not causal conclusions; format, topic, audience, distribution and sample selection can confound results.

**Transfer decision:** Do not turn a small creator sample into a prescriptive style profile. If a Synthixx taste-genome experiment is built, require a user-owned dataset, record sample size and missing fields, keep performance metrics separate, report correlations as hypotheses, and never let extracted ranges override the brief or human art direction. Existing craft-learning acceptance rules (paired baseline/candidate tests plus human review) remain the stronger gate for global craft lessons.

### Track E — Bloodmotion source inspection

Inspected Bloodmotion dev source files including app/render.blood, app/stage.blood, app/package.blood, and the repository tree.

- This is a distinct compiled engine/package, not a drop-in Remotion helper. The render path coordinates multiple draw processes, piece-based output, caching/reuse of earlier pieces, audio extraction/mux-related work and GPU fallback.
- The package depends on the Blood language runtime and native/FFI-backed modules including DOM, JS VM, graphics, media, H.264 and sound. That is a meaningful build/runtime and maintenance boundary.
- The renderer source includes font-pack discovery and explicit fallback behaviour; font availability and shaping fidelity therefore need dedicated tests, not assumptions.
- The current source inspection does not establish cross-platform compatibility, output parity, cache correctness for Synthixx projects, or a performance advantage on the user's hardware.

**Transfer decision:** Keep Bloodmotion isolated. Next validation is a minimal fixture matrix: install/build reproducibility, HTML/CSS/SVG feature coverage, font shaping, image/video asset loading, absolute-time determinism, audio sync/mux, cache invalidation, CPU/GPU fallback, and visual comparison against the same Remotion composition. No production adapter or renderer switch until these pass on supported target hardware.

### Current implementation priorities

| Track | Evidence-backed gap | Next build unit | Gate |
|---|---|---|---|
| Media | Fingerprinted per-slot human review ledger implemented; CLI and regression tests exist. Actual human review decisions and candidate-fit measurements remain separate evidence gaps | Run review workflow on real project assets; add crop/technical measurements only if they improve current selection workflow | Existing media selfchecks, rights tests and fingerprint-staleness checks remain green |
| Sound | Visual moment proposals not mapped into Synthixx cue workflow | Read-only moment-analysis prototype/report | False-positive/false-negative review; no automatic cue insertion |
| Taste | No controlled dataset-to-style hypothesis report | Dataset quality + sample-size/confounder report prototype | Never auto-apply style rules; human acceptance remains required |
| Bloodmotion | Runtime and output compatibility unproven | Minimal build/fixture feasibility matrix | No production dependency or renderer migration |
| Animation | Creative benchmark films still missing | Baseline/candidate render runs for briefs 10, 14 and 17 | Technical gates + blind human review |

**Status:** source inspection complete for the files named above; implementation and creative validation remain in progress. External scripts have not been copied into the production skill.

## Track B build increment — fingerprinted shot-slot review

**Implemented:** `scripts/media_review.py` and `tests/test_media_review.py` (commits a3f8e93 and 2ad9be2).

This additive review ledger is separate from the existing `media.json` rights manifest. It records project-relative asset path, shot/block slot, optional candidate ID, human decision, reason, visible observations, timestamp and SHA-256 of the reviewed bytes.

- `approved` requires at least one explicit visual observation.
- `rejected` requires a reason; rejection does not imply a rights problem.
- `needs_review` remains a visible warning.
- Replacing or re-encoding the media invalidates the old approval via fingerprint mismatch.
- Path traversal and missing assets are rejected.
- Records are updated by (asset, slot), avoiding duplicate decisions.
- No external package, provider call, automatic semantic score or automatic approval.

Example:
```bash
python S/scripts/media_review.py --project <film> add --file public/video/clip.mp4 --slot S2 --status approved --reason "Matches the narration" --observation "Subject remains clear in target crop"
python S/scripts/media_review.py --project <film> check
python S/scripts/media_review.py --project <film> list
```

**Boundary:** this first increment captures the human decision and staleness, not automated crop/shot measurements. It does not modify `media.json` or replace licence checks. Candidate-fit measurement and a reviewed contact-sheet workflow remain separate follow-up work.

## Track C implementation overlap check

A further inspection of Synthixx `references/sound.md`, `scripts/audio_assets.py` and `scripts/score.py` confirms substantial existing sound infrastructure: voice-first measured timing, word-aligned ducking, licensed/recorded SFX, sync-point offsets, event-specific cue policy, mix/loudness checks, and a video rhythm analyser that already measures frame-difference motion and candidate cut points. Therefore a second generic motion/cut detector would duplicate existing capability.

**Decision:** no new detector has been added. The next Sound Design increment must target a demonstrated gap after comparing the current cue/event schema with rendered-output verification. External moment detection is only a candidate for a read-only cross-check, and only if it catches meaningful events that Synthixx's current analysis misses. Preserve the established project-specific sound direction; external density/volume heuristics are not universal defaults.


## Verification and research addendum — 2027-01-01

### CI failure root cause and correction

The failed Python self-check runs were inspected at the job-log level. The failing assertion was not in the new media-review implementation: `tests/test_skill_md.py::test_small_enough_to_read_every_time` enforces a maximum 9,000-byte `SKILL.md`. The optional-extension paragraph had pushed the file above that budget (9,374 bytes). The optional-tool description was shortened without changing the seven-step workflow, renderer, or feature behaviour. The current `SKILL.md` remains below the separate 9,000-byte instruction-read budget; check its live size before making further edits rather than relying on this historical byte count.

The MediaPicker unit tests completed successfully in run 53173980838. In the failed runs, the Remotion smoke job, TypeScript check, MP4 smoke render, golden fixture render, continuity fixture, UI-kit fixture and resumable-render checks all passed; the Python job reached the test suite and ran 494 tests, with the single size-budget assertion failing. The earlier 9,000-byte `SKILL.md` failure was resolved by shortening the optional-extension paragraph without changing the seven-step workflow. Subsequent workflow runs #53180182663 and #53180201309 passed. The later installer duplicate-import cleanup is also verified: run #53181996228 (workflow run #336) completed successfully. The current file remains under the independent 9,000-byte instruction-read budget; this is unrelated to package file count.

### Track D — Taste Genome source audit

Reviewed the public Taste Genome skill page and its disclosed `genome.py` workflow (MIT; updated 2026-11-21): it extracts per-video duration, cut rate, first-motion timing, motion energy, colour, face/text presence, loudness and BPM, then compares top-third and bottom-third videos using medians, rank correlation and effect size.

Two implementation cautions matter before any port:
- The skill documentation says 8 videos are needed for hints, but the visible script's hard gate checks fewer than 4 before exiting while its error message says 8. Synthixx should enforce its documented sample policy itself rather than inheriting that inconsistency.
- The output's suggested ranges are associations, not causes. Small or mixed-format samples, viral outliers, collabs and paid distribution can dominate results.

**Decision:** no Taste Genome code copied and no style rules auto-generated. Synthixx already has a more conservative craft-learning ledger requiring human review and paired baseline/candidate results on at least two independent briefs before cross-project acceptance. The appropriate next taste increment is a read-only dataset audit (matched-file count, platform/format grouping, missing metric coverage, outlier flags and sample reliability) before any performance-to-style interpretation. Keep project/brand direction separate from global craft lessons.

Source: https://qiyas.cc/ai-skills/taste-genome/

### Track E — Bloodmotion current compatibility correction

A fresh read of the current public Bloodmotion README shows its support story has advanced beyond the earlier source snapshot. It now documents Windows 10/11 x86-64 installation, Linux x86-64/arm64 and macOS 15+ Apple silicon; it also states that ordinary rendering does not require a GPU. The README lists WebGL on macOS, WebGPU outside Linux x86-64, Intel Macs and Windows arm64 as current limitations. Its benchmark figures and Chrome-fidelity numbers are upstream-reported claims, not independent Synthixx results.

This updates the platform assumptions only; it does not change the architecture decision. Bloodmotion remains a separate renderer with a distinct HTML/CSS/SVG/canvas/WebGL/GSAP runtime and native dependencies. The README's Windows support makes a controlled Windows 10 x86-64 feasibility test plausible, but no compatibility, speed or output parity is yet established for Synthixx compositions.

**Next isolated test:** on a disposable fixture, install the pinned release, run `doctor`, render the same simple time-addressable composition with Remotion and Bloodmotion, compare exact frame timestamps, fonts/shaping, crop/alpha, frame pixels, audio sync and output duration; repeat after changing one early frame to test cache invalidation. Do not add a production dependency or migration path until results are repeatable.

Sources: https://github.com/bikinmotion/bloodmotion and https://github.com/bikinmotion/bloodmotion/blob/dev/NOTICE.md

### Updated track status

| Track | Current state | Next evidence gate |
|---|---|---|
| Animation | Research plan and brief 17 committed; renderer CI fixtures pass, but creative baseline/candidate renders for briefs 10, 14 and 17 are not yet reviewed | Render paired creative films and complete blind human review |
| MediaPicker | Fingerprinted shot-slot review ledger and tests committed; latest CI run #336 passed | Candidate-fit measurements/contact-sheet review remain optional follow-up; collect real human review records before claiming selection quality gains |
| Sound design | Existing analysis and cue/mix systems audited; duplicate detector intentionally not built | Identify a rendered-output verification gap before adding code |
| Taste | Taste Genome source audited; no code imported | Build read-only dataset quality/confounder report only if a real user dataset is available |
| Bloodmotion | Current platform claims rechecked; isolated Windows feasibility path identified | Run pinned-release parity fixture; no production integration |


## Track D build increment — read-only Taste dataset audit

**Implemented:** `scripts/taste_dataset_audit.py` and `tests/test_taste_dataset_audit.py`.

Usage:
```bash
python S/scripts/taste_dataset_audit.py metrics.csv
python S/scripts/taste_dataset_audit.py metrics.csv --json taste/audit.json --markdown taste/audit.md
```

Input CSV requires `file,platform,format`; optional numeric metrics are `views,saves,shares,avg_watch_pct,follows`.

The report:
- separates platform and format groups rather than mixing unlike videos;
- reports metric coverage, missing/invalid values and medians;
- flags duplicate file rows and incomplete records;
- flags IQR outliers for manual inspection without removing records;
- labels sample bands as source-derived hints, not statistical guarantees;
- explicitly prohibits causal claims, automatic ranking and style recommendations.

No video features are extracted and no creator data is sent anywhere. The audit is read-only; it neither edits the CSV nor the craft-learning ledger. It is a preflight gate only. Actual performance-to-style analysis remains out of scope until a real, user-authorized, sufficiently comparable dataset is supplied and reviewed.

**Tests added:** platform/format separation, duplicate and missing-value reporting, invalid numeric handling, outlier retention, required-header validation and non-causal reporting. CI is the verification gate; do not claim it passed until the new run completes.

### Updated status

| Track | Current state | Next gate |
|---|---|---|
| Taste | Read-only dataset preflight implemented; no style rules generated | Run on an owner-supplied dataset; review comparability and missing metrics |
| Animation | Blind A/B/C review utility already exists; creative films not yet generated | Use identical source assets and prompts for baseline/current/candidate arms, then blind-review 10, 14 and 17 |
| Sound | Existing cue and mix analysis audited | Build rendered cue-verification only if current output checks show a measurable gap |
| MediaPicker | Human shot-slot decisions are hash-bound | Add crop/technical candidate measurements only when tied to current media pipeline |
| Bloodmotion | Separate-engine feasibility remains unproven | Run pinned build on disposable Windows fixture; no production dependency |


**Packaging note (superseded):** the initial package builder imposed a 200-file ceiling and omitted the audit utility. That ceiling is not treated as a product constraint: the installer now retains `scripts/taste_dataset_audit.py` and no longer rejects complete packages based on a fixed file count. If a specific host rejects an archive, handle that as a host-specific delivery issue rather than deleting skill capabilities.


### Benchmark harness regression coverage

Added `tests/test_benchmark_blind_review.py` to invoke the existing blind-review utility selfcheck as part of the Python suite. This checks the anonymous-label/key workflow, metadata warning behaviour and review controls as a regression test. It validates the review tool only; it does not generate creative films or replace the human review gate.


## Packaging policy correction and verification (2027-01-01)

The fixed 200-file limit was an assumed Claude app packaging constraint, not a verified universal Agent Skills limit and not a valid reason to omit capability. The package builder no longer rejects a complete archive based on that ceiling and no longer excludes `scripts/taste_dataset_audit.py` from the distributable. The installer selfcheck now builds a real `.skill` archive and inspects its contents, asserting that the taste dataset audit and hash-bound media review utility are present while the installer itself remains excluded as maintainer tooling. A host-specific upload rejection, if encountered, must be recorded against that exact host and version; it must not silently shrink the core package.

The root `SKILL.md` remains within its separate 9,000-byte instruction-read budget. This is an instruction-file quality/test constraint, not an archive file-count limit.
