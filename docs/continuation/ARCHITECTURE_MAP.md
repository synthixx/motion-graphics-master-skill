# Architecture Map — Verified Starting Inventory

**Last updated:** 2026-12-30  
**Status:** PARTIAL — this is a verified starting map, not a complete source audit.  
**Rule:** Update each section only after inspecting the current source and callers.

## 1. Product and agent entry points

| Path | Known role | Verification needed |
|---|---|---|
| `SKILL.md` | Agent operating instructions; seven-step film workflow and command entry | Trace every step to implementation and exact CLI |
| `README.md` | User-facing product description, install instructions, capabilities and limits | Reconcile all claims against code and tests |
| `film/start.py` | Workflow step discovery / next-step interface | Inspect parser, state machine, step files and tests |
| `scripts/engine.py` | Synthixx Studio setup/open/stop commands, as documented in README | Verify source and MCP integration |
| `film/render.mjs` | Browser preview/render entry point, as documented in README | Trace render lifecycle and dependencies |
| `legacy/storymotion/` | Legacy/second skill; protected compatibility boundary | Inventory without modifying |

## 2. Visual engine surfaces

| Path | Documented responsibility | Known primitives / concern |
|---|---|---|
| `film/parts.js` | Reusable motion/design helpers | `morph`, `blend`, `inside`, `carry`, `sweep`, `under`, `stroke`, `along`, `brush`, `captured`, `pieces`, `menu`, `browser`, `toggle`, `button`, `cursor`, `finger`, `phone`, `ring`, `bars`, `plot`, `orbit`, `lean`, `liquidGlass`, `windowLight` — confirm exports, signatures and tests |
| `film/stage.js` | 3D stage and presentation | `stage()`, `S.slab()`, `S.print()`, `S.clear()`, `S.pose(t)` documented; inspect geometry, materials, lighting, camera, focus and render lifecycle |
| `film/sounds.py` | Sound selection/placement | Inspect licence/provenance model and timing |
| `film/mix.py` | Audio mixing | Inspect track model and loudness workflow |
| `scripts/mix_check.py` | Audio measurement / mix validation | Inspect measurement semantics and compare with other scripts before reuse |

## 3. Reference learning and training foundation

| Path | Responsibility |
|---|---|
| `references/style-profile.md` | Reference study, measured style profiles, multi-technique extraction and originality boundaries |
| `references/motion-craft.md` | Motion craft guidance, technique-to-engine mapping, capability labels and visual quality gate |
| `scripts/ref_study.py` | Reference video analysis; inspect implementation and its dependency on audio/measurement helpers |
| `scripts/reference_grammar.py` | Structured shot/technique grammar validation and Markdown export |
| `schemas/reference-grammar.schema.json` | Machine-readable reference grammar contract |
| `skill-training/ROUND_1_RESEARCH.md` | Research ledger; reference links and evidence status |
| `skill-training/examples/multi-technique-sample.json` | Synthetic example only; not a real inspected reference |

## 4. Quality checks and workflows

README currently documents these checks; confirm actual files, arguments, test coverage and CI use:
- `depth_check.py`
- `rhythm_check.py`
- `fill_check.py`
- `smooth_check.py`
- `motion_check.py`
- `mix_check.py`
- `a11y_check.py`
- `film_lint.py`

Known workflow path:
- `.github/workflows/reference-grammar.yml` — JSON schema syntax check, reference grammar self-check, sample validation/report generation. Confirm actual CLI parser options and inspect Actions result before marking green.

## 5. Protected boundaries

- Do not modify `legacy/storymotion/` as part of visual engine work unless the owner explicitly changes scope.
- Do not replace the seven-step workflow.
- Do not break current film project formats, render entry points, CLI commands or agent install behaviour.
- Do not commit private user references, source footage or unlicensed media.
- Do not bump version/release metadata as part of internal foundation work.

## 6. Required completion of this map

The next agent must inspect and add:
1. Full repository tree, including all top-level directories and important subdirectories.
2. Every executable entry point and CLI parser, including exact commands and flags.
3. Renderer architecture: scene model, timeline, frame clock, browser/Canvas/WebGL/Three.js path, render output, frame seeking and caching.
4. All engine exports with signatures, source locations, callers and tests.
5. Typography pipeline: shaping, font loading, measurement, wrapping, RTL/bidi, per-word/per-glyph animation and rendering.
6. Stage pipeline: geometry, materials, textures, lighting, camera, focus, shadows, post-processing and hardware fallback.
7. Audio pipeline: asset provenance, beat mapping, cue timing, mix, loudness and final mux.
8. Tests/fixtures and exact command to run each.
9. Dependency map and platform constraints.
10. Known bugs and regression risks, with source/test evidence.

## 7. Capability matrix template

| Capability | Source + function | Callers | Test / fixture | Status | Limitations / next action |
|---|---|---|---|---|---|
| Typography layout | TBD | TBD | TBD | NOT VERIFIED | Trace input-to-render path |
| Per-glyph 3D motion | TBD | TBD | TBD | NOT VERIFIED | Do not assume absent until source inspected |
| Character rig/performance | TBD | TBD | TBD | NOT VERIFIED | Identify actual rig/simulation support |
| Camera choreography | TBD | TBD | TBD | NOT VERIFIED | Trace stage and render API |
| Material/light | TBD | TBD | TBD | NOT VERIFIED | Inventory stage materials and lights |
| Procedural particles | TBD | TBD | TBD | NOT VERIFIED | Check existing helpers and deterministic model |
| Match transitions | TBD | TBD | TBD | NOT VERIFIED | Check timeline and compositing APIs |
| Urdu/Arabic shaping | TBD | TBD | TBD | NOT VERIFIED | Test real connected-script strings |
| Audio sync/mix | TBD | TBD | TBD | NOT VERIFIED | Trace cue and mix pipeline |

## 8. Verification log

- **2026-12-30:** Initial map created from current repository documentation and known paths. This is documentation-level inventory only. No complete source-tree walk, build, render or full test suite is claimed.
