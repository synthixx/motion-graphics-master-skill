# Changelog

Notable user-facing changes are recorded here. Versions and dates are added only when a release is actually cut.

## Unreleased

- V11 M1: `continuity.tsx` one-take kit (`SharedElement` morph chain, `focusKey` push camera, `Orbit` collapse, `Ripple`) and `TypeOn` grapheme-safe caret headline; `morphBox` colours interpolate.
- V11 M2: `rhythm_check.py` measures still %, longest hold, cold vs motion-masked cuts and fps against the `ui-promo` profile (calibrated on 12 reference reels).
- V11 M1-B/C: `ui.tsx` real-fidelity UI parts (window, composer, message, notification, search, dock, cursor); `MAT` material timing; renderer entrances default to scale-from-0.9 (`render.enter`: scale | from | rise | none) and device frames lose their grey placeholder bars; `UiKitSmoke` fixture rhythm-gated in CI.
- 60 fps `ContinuitySmoke` fixture (9:16 + 16:9) rendered and rhythm-gated in CI; `selfcheck.mjs` runs kit selfchecks in Node.
- Add a curated installer for Claude Code, Codex, Gemini CLI and Cursor.
- Add platform paths, native Gemini CLI guidance, update safety and a compatibility matrix.
- Add optional Codex UI metadata in `agents/openai.yaml`.
- Add installer selfchecks and CI coverage; verify the separate `storymotion/` skill is excluded.
- Clarify which render, creative, audio and host compatibility capabilities are verified versus in progress.
