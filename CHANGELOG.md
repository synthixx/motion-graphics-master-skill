# Changelog

Notable user-facing changes are recorded here. Versions and dates are added only when a release is actually cut.

## Unreleased

- V11 M1: `continuity.tsx` one-take kit (`SharedElement` morph chain, `focusKey` push camera, `Orbit` collapse, `Ripple`) and `TypeOn` grapheme-safe caret headline; `morphBox` colours interpolate.
- V11 M2: `rhythm_check.py` measures still %, longest hold, cold vs motion-masked cuts and fps against the `ui-promo` profile (calibrated on 12 reference reels).
- V11 M6 Release: `new_project --formats 16x9,1x1` registers re-composed formats and `format_check.py` fails a centre crop; `a11y_check.py` (WCAG 2.3.1 flash approximation, captions on voiced films, theme contrast); `locale_check.py` (Urdu/Arabic-script: rtl, a font with the glyphs, no per-letter split); kit `Captions` turn rtl for Urdu words (no tracking or caps) and break on ۔ ، ؟; `release_gate` always runs accessibility + localisation; benchmark briefs `04-kinetic-type` + `05-data`, the V11 blind protocol and `blind_review --need 3`; `docs/V11_RELEASE_NOTES.md` (not tagged until the owner's benchmark is won).
- V11 M5 Studio: `memory.py` keeps failure + brand memory in `taste/memory.json` (rejected failures become regex guards on plan.md / the film's code; `check` stops the repeat brief, `tests/fixtures/memory-repeat`); `memory.py propose` writes verified lessons as a diff of `references/taste.md` for the owner; best-of-N on Weight-3 shots only (`- Variants:` / `- Pick:` in plan_check, kit `variant()`, `best_of.py` side-by-side sheet for the critic).
- V11 M4 Assets + Audio: `media.json` entries carry a decision record (`route` reuse | code | user | licensed | generated | 3d, `used_in` shots, `why`, `build`); `media.py check --plan plan.md` fails on unknown shots, unknown routes and generated files without a source; `beats.py` adds energy `sections` + `peak`; `VoiceAwareMusic` takes `energy`/`startSeconds` and levels the bed under the voice; the smoke fixture has its own `media.json`, checked in CI.
- V11 M3 Brain: SKILL.md is one flow (203 → 133 lines; the V2/V3/V4 overlays moved to `references/studio-pipeline.md`, a test keeps every tool reachable); plans name a `Treatment`, Weight-3 shots an `Attention` path, shots a `Handoff` (printed as the continuity chain); `ui-promo` mode and genre profiles in `modes.md`, `new_project.py --profile ui-promo` = 60 fps; `plan_check` selfcheck now runs in CI. The installer keeps its `--update` backup in a sibling `skills-backup/` folder.
- V11 M2 Eyes: `fill_check.py` catches a small card on a void (calibrated on 12 reels); `film_lint` fails fake-UI placeholder bars and skips the kit's own files (fresh projects lint clean again); critic reports that do not pass must list structured repairs (location, cause, fix, severity, regression checks); `release_gate.py` reports technical and creative verdicts separately and `--profile ui-promo` adds rhythm and fill gates.
- V11 M1-B/C: `ui.tsx` real-fidelity UI parts (window, composer, message, notification, search, dock, cursor); `MAT` material timing; renderer entrances default to scale-from-0.9 (`render.enter`: scale | from | rise | none) and device frames lose their grey placeholder bars; `UiKitSmoke` fixture rhythm-gated in CI.
- 60 fps `ContinuitySmoke` fixture (9:16 + 16:9) rendered and rhythm-gated in CI; `selfcheck.mjs` runs kit selfchecks in Node.
- Add a curated installer for Claude Code, Codex, Gemini CLI and Cursor.
- Add platform paths, native Gemini CLI guidance, update safety and a compatibility matrix.
- Add optional Codex UI metadata in `agents/openai.yaml`.
- Add installer selfchecks and CI coverage; verify the separate `storymotion/` skill is excluded.
- Clarify which render, creative, audio and host compatibility capabilities are verified versus in progress.
