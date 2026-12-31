# v16.1 — Selective Motion-Design Engineering Integration

**Status:** Approved implementation blueprint; implementation is gated by the tests in this document.  
**Target:** Existing Motion Graphics Master v16.1.  
**Principle:** Extend the current production system. Do not replace it, fork it, or create a parallel skill.

## 1. Non-negotiable architecture

The Motion Graphics Master already owns the end-to-end production workflow: brief, story, script, shot design, stills, motion/sound, final QA and delivery. Synthixx Studio remains the interactive timeline/editor, and the existing film renderer remains the rendering authority.

Cinetic is a source of selectively useful motion-design engineering patterns, not a new foundation.

Preserve without redesign:
- The seven-step production workflow and its approval gates.
- The existing research, story, script, voice, visual Bible, style-profile and 3D workflows.
- `film/render.mjs`, `film/start.py`, the current film format and incremental render behaviour.
- Synthixx Studio and its MCP tools, timeline, human takeover and approval model.
- Existing QA scripts and their thresholds until a measured test proves a better threshold.
- `storymotion/` and all existing working templates.
- The current light-first visual direction and the user's established style preferences.

No existing public API, file format, command, template or workflow may be removed or silently renamed as part of this integration.

## 2. What was inspected

Cinetic repository: `Leonxlnx/cinetic`, inspected on 2026-12-31.

Relevant source files and the inspected Git blob identifiers:
- `skills/cinetic-studio/SKILL.md` — `9aeed85c2ec22538663bcf2f0618a9916e5e23db`
- `skills/cinetic-studio/scripts/graphic.py` — `432d72344d3463d5e74d74faebc90406020b60d5`
- `skills/cinetic-studio/scripts/kinetic.py` — `f40c82ee11c393f1112edba4daf5e215ae813f9c`
- `skills/cinetic-studio/scripts/lettering.py` — `cf1c934165705db4ab5cde141cda39c0312e4b59`
- `skills/cinetic-studio/scripts/fx.py` — `1d7e3141092e57db0f0799ed8a93c24f6f9a172a`
- `skills/cinetic-studio/scripts/tempo.py` — `328f0415be99b6d896ba329dc276fcd464f31c1b`
- Cinetic `LICENSE` — `48a2f6640b81ff8eca9ce7f6a96337692713ef5b`

Important distinction: Cinetic Studio 3.1 and the older Cinetic 2 Remotion kit are separate systems. The often-mentioned 192-piece kit belongs to Cinetic 2; it must not be represented as a Cinetic Studio 3.1 feature.

This document records an engineering study, not a claim that Cinetic code has already been copied or that the features below are already implemented.

## 3. Integration map

| Cinetic concept | Synthixx destination | Decision |
|---|---|---|
| Whole-line shaping, optical placement, safe-area checks | Existing typography/layout layer | Port behaviour only where our renderer lacks an equivalent |
| Phrase alternates and stable-prefix replacement | Existing word/phrase animation system | Add as an optional advanced typography capability |
| Path-based lettering and moving footage inside type | Existing film renderer and visual asset pipeline | Add as scene-level compositing primitives |
| Matte, ink transfer, coarse/halftone cuts, shape exchange | Existing transition/compositing layer | Implement as selectable transition families |
| Word/phrase waveform timing | Synthixx Studio timeline and existing `words.json` | Extend existing editor; do not add a second editor |
| Visual activity and quiet-passage detection | Existing rhythm/editorial QA | Add diagnostic evidence, never an automatic artistic verdict |
| Same-instant seam comparison | Existing render/transition QA | Add targeted frame-pair tests |
| Matched-loudness music audition | Existing sound workflow | Add a controlled A/B review step |

## 4. P0 — Typography intelligence

### Goal
Make typography behave as a designed visual object, not merely a text layer with an entrance animation.

### Capabilities to build
1. **Measured line layout:** measure actual ink bounds, optical centre, baseline, tracking and safe-area fit before animation.
2. **Phrase alternates:** shape complete phrase variants and align stable prefixes to the same origin; reject unsafe replacements rather than silently shifting the line.
3. **Word/cluster selection:** animate selected words or glyph clusters while preserving the shaping context of the full line.
4. **Path lettering:** place text along a curve with controllable orientation, spacing and direction; keep the path and text in the same coordinate system.
5. **Text-as-mask:** use glyph coverage as a matte for footage, colour fields or another scene layer.
6. **Morph handoff:** allow a word, glyph group or stroke to become the next scene's visual carrier.
7. **Typography QA:** detect overflow, clipping, collisions, unreadable size, unstable baselines and excessive line changes.

### Engineering constraints
- Preserve Unicode text, shaping, ligatures, combining marks, right-to-left scripts and mixed-script handling. Never assume Latin-only input.
- Do not split text into individual characters by default. Prefer shaped word/cluster ranges and preserve grapheme boundaries.
- Do not silently shrink text to force a fit. Rephrase, reflow or stage successive reads.
- Keep layout measurement deterministic and cacheable.
- Evaluate the lightest viable font-shaping implementation against the current browser renderer before introducing Skia/HarfBuzz or other heavy dependencies.
- Keep any new feature opt-in at the scene level until regression coverage is complete.

### Acceptance tests
- Long and short phrases retain stable alignment across alternates.
- Urdu/Arabic, Latin, mixed-script, punctuation and combining-mark test strings render without dropped or reordered glyphs.
- Text never leaves declared safe areas without an explicit creative override.
- Path text has no abrupt orientation flips at curve joins.
- Text-mask edges remain stable across frame rates and render quality settings.
- A word morph has a visible, explainable handoff to the next scene.

## 5. P1 — Advanced transition compositor

### Transition families
1. **Advancing matte:** a controllable coverage field reveals the incoming plate while preserving exact start/end frames.
2. **Ink transfer:** a designed mask/shape carries visual material from one plate to another.
3. **Coarse cut:** detail resolves into a stable pixel/block grid, switches at a defined instant, then resolves the incoming plate.
4. **Halftone transition:** ordered dot/line coverage changes the visible plate; the pattern must remain anchored and not crawl.
5. **Shape morph:** compatible contours interpolate between states; incompatible topology must fall back to a matte or designed handoff rather than produce invalid geometry.
6. **Footage-through-type:** a moving plate is revealed through shaped glyph coverage.
7. **Layered compositing:** explicit premultiplied-alpha and colour-space rules for all operations.

### Renderer contract
- Every transition is a pure function of time and input plates.
- Progress 0 returns the original outgoing plate exactly; progress 1 returns the incoming plate exactly.
- No hidden timers, random frame variation, or stateful mutation.
- Dimensions, pixel format, alpha convention and colour space are validated.
- Motion blur/subframe rendering must use the same transition switch instant for every shutter sample.
- A transition is chosen only when it supports the story or visual handoff; do not turn the film into a transition demo.

### Acceptance tests
- Exact endpoint equality at progress 0 and 1.
- No NaN/Inf, invalid dimensions, alpha fringes or unbounded allocations.
- Repeat renders produce identical frames.
- Seam strips show no one-frame flash, pop or geometry jump.
- Low-resolution preview and final render preserve the same transition timing.

## 6. P2 — Audio and word-timing precision

Extend the existing voice alignment and Synthixx Studio timeline; do not fork the timing data.

### Capabilities
- Waveform-backed manual correction of word start/end times.
- Phrase grouping and ungrouping while preserving the original word records.
- Before/after alignment audition and a clear indication of uncertain timestamps.
- Save corrected alignment back to the canonical `words.json` schema.
- Matched-loudness A/B music audition so perceived loudness does not bias selection.
- Frame-accurate SFX contact points, with overlap/true-peak checks against speech.
- Preserve the existing voice-first mix and loudness targets unless a project explicitly specifies otherwise.

### Data and safety rules
- Keep source audio untouched; store corrected timing as project data or a reversible sidecar.
- Never invent transcript words to fill a gap.
- Never claim word-level alignment is exact when the aligner reports uncertainty.
- Manual corrections must be undoable and survive project reopen/replay.
- Do not add a second timeline/editor UI.

### Acceptance tests
- Corrected word boundaries survive save/reopen and export.
- Phrase operations do not lose or duplicate words.
- A/B music candidates are level-matched before the user chooses.
- Existing `mix_check.py` still passes on the final encoded file.
- Voice, music and SFX are checked on the rendered output, not only on source tracks.

## 7. P3 — Visual inspection and editorial diagnostics

Add evidence to the current QA pipeline; do not replace human review or existing gates.

### Diagnostics
- **Frame activity map:** identify long low-change passages and high-change bursts.
- **Core/edge activity:** distinguish a busy border from a static focal subject.
- **Transition seam review:** inspect short frame strips around every handoff.
- **Same-instant comparison:** compare outgoing/incoming scene states at the exact shared timestamp.
- **Typography visibility:** measure text bounds and contrast, then require a human readability check.
- **Collision review:** detect overlapping bounding boxes and unsafe margins where geometry is available.
- **Encoded-output review:** sample the final MP4 after encoding to catch codec/export artefacts.
- **Diagnostic provenance:** report tool, version, sample rate, time range and whether a result is measured or inferred.

### Interpretation rules
- Pixel activity is not storytelling quality.
- Optical flow is not proof of camera movement or object identity.
- A quiet passage is not automatically a defect.
- A high-motion passage is not automatically engaging.
- Diagnostics point to timestamps and frames for review; they do not rewrite a film or lower a gate automatically.

### Acceptance tests
- Each warning includes a time range and reproducible evidence.
- Known static/quiet shots do not become false failures solely because they are quiet.
- Known pans, zooms, morphs and parallax scenes are represented in regression fixtures.
- Human review remains mandatory for composition, story clarity and aesthetic quality.

## 8. P4 — Benchmark and regression programme

Use the existing benchmark harness and keep the inputs versioned. The extended integration tests are now specified in `benchmark/briefs/07-typography-transition.md` and `benchmark/briefs/08-audio-timing-qa.md`; retain the original documentary, promo and explainer baselines too.
- **Product launch:** 15 seconds; real UI; typographic transformation; two designed handoffs.
- **Narrated explainer:** 30 seconds; supplied voice; word timing; footage-through-type; one evidence-led comparison.
- **Talking-head edit:** 20 seconds; supplied footage; pause removal; captions; B-roll; music and SFX.

For every baseline and upgraded render, keep:
- Prompt, script, source assets and licence notes.
- Renderer and skill commit identifiers.
- Project spec, timing JSON and sound cues.
- Preview and final render metadata.
- Contact sheets and seam strips.
- QA outputs, including explicit NOT RUN states.
- Independent human review notes.

### Scorecard (100 points)
- Story clarity: 15
- Visual composition and craft: 15
- Motion quality and continuity: 15
- Typography: 15
- Audio and synchronization: 10
- Scene variety and pacing: 10
- Technical/export correctness: 10
- Editability and reproducibility: 10

Do not publish a comparative winner from a single model's self-review. Use at least one independent reviewer and actual full-resolution playback with sound.

### Release gates
A feature is not marked complete until:
1. Unit tests pass.
2. Existing regression tests pass.
3. The three benchmark films render without breaking old projects.
4. Final encoded output is inspected at full size and heard with sound.
5. No existing feature or workflow regresses.
6. Documentation and changelog describe only verified behaviour.

## 9. Implementation sequence

| Phase | Work | Exit condition |
|---|---|---|
| 0 — Baseline | Record current API, test status and benchmark renders | Reproducible baseline |
| 1 — Typography core | **Implementation landed:** measured run metrics, binary-search font fitting, fixed-anchor phrase alternates, grapheme-safe selection, path text and footage-through-type primitives in `assets/kit/typography-intelligence.tsx` | TypeScript/render smoke and multilingual visual tests still required |
| 2 — Transition core | **Implementation landed:** endpoint-clamped matte, deterministic coarse-grid cut, anchored halftone and ink-transfer primitives in `assets/kit/transition-compositor.tsx` | Endpoint pixel equality, frame-repeat and seam tests still required |
| 3 — Studio timing | **Core data utility landed:** reversible `words.json` timing correction and phrase-group metadata in `scripts/word_timing.py`; original transcript records remain intact | Unit tests and a real Studio waveform UI integration are still required; no second editor has been created |
| 4 — QA diagnostics | **Activity diagnostics landed:** FFmpeg-sampled grayscale frame activity, core/edge activity, quiet-passage and high-change timestamp reports in `scripts/activity_check.py` | Run on encoded benchmark films; seam-strip integration remains open |
| 5 — Audio audition | **Measurement utility landed:** `scripts/music_ab.py` measures integrated loudness/true peak and recommends safe matched audition gain without modifying source files | Actual listening, frame-accurate contact-point review and final `mix_check.py` remain required |
| 6 — Benchmarks | Added two focused briefs and a reviewer scorecard to the existing blind-review harness | Baseline/upgraded renders, supplied audio fixtures and independent full-resolution review remain outstanding |

Do not start a later phase by weakening or bypassing an earlier gate. Build one phase at a time and keep each phase independently reversible.

## 10. Licence and attribution boundary

Cinetic's inspected repository includes an MIT licence with copyright notice **Copyright (c) 2026 Leonxlnx**.

- No Cinetic source code is copied by this planning document.
- If a future implementation copies or adapts a substantial portion of Cinetic code, include the original copyright and full MIT permission notice in a third-party notices file distributed with the affected code.
- No promotional credit, logo placement, endorsement claim or product dependency is required by the MIT licence.
- Keep copied/adapted MIT portions clearly identifiable internally and do not claim those portions are exclusively proprietary Synthixx code.
- Prefer independently implementing the documented technique when that is simpler and avoids importing an unnecessary dependency.
- Re-check the exact source file and licence at the time of adoption; do not rely only on this snapshot.

## 11. Explicit non-goals

This integration must not:
- Replace the Motion Graphics Master workflow with Cinetic.
- Create a separate Cinetic-based skill or a second motion engine.
- Replace Synthixx Studio or build a competing timeline.
- Copy the complete Cinetic Python/Skia/HarfBuzz stack without a measured need.
- Remove or rewrite `storymotion/`, existing templates, film formats or QA scripts.
- Add visual effects merely to increase feature count.
- Claim superiority over Cinetic without the benchmark programme above.

## 12. Definition of done

The integration is complete only when the selected typography, transition, timing, inspection and audio capabilities are native parts of the existing Motion Graphics Master workflow, use its current project data and renderer, pass the acceptance tests, preserve old projects, and have verified before/after benchmark evidence.

Implementation note (2026-12-31): the optional typography and transition modules plus reversible timing, activity and loudness-measurement utilities have been committed to `main`. Their presence in the repository is not proof of visual/render quality. GitHub Actions initially exposed a TypeScript SVG typing issue, an overlong skill instruction file and two incorrect test expectations; fixes have been pushed. The corrected workflow is running. Typecheck has passed in the latest smoke job, but complete CI, encoded render verification, Studio UI integration and independent benchmark review remain outstanding. This document remains the implementation contract for those release gates.
