# V11 release notes (draft until the owner's blind benchmark is won)

Status: **not tagged.** `v11.0` follows a blind owner win on ≥ 3 of 4 briefs against `v6.0.0` (`benchmark/README.md`,
"V11 release benchmark"). Until then this file is the evidence and the known limits, not a release claim.

## What V11 changes (by milestone)
- **M1 Craft:**
  - `continuity.tsx` one-take kit, `TypeOn`, and real-fidelity `ui.tsx` parts.
  - `MAT` material timing.
  - Renderer entrances scale from the source.
- **M2 Eyes:**
  - `rhythm_check.py` and `fill_check.py`, calibrated on 12 private reference reels (numbers only in the repo).
  - film_lint fake-UI rule.
  - Critic repairs.
  - Separate technical and creative verdicts.
- **M3 Brain:**
  - `Treatment`, `Attention` and `Handoff` in plans.
  - Genre profiles; `ui-promo` runs at 60 fps.
  - SKILL.md is one flow.
- **M4 Assets + Audio:**
  - Asset decision record in `media.json`.
  - `beats.py` energy map.
  - Energy-levelled `VoiceAwareMusic`.
- **M5 Studio:**
  - `memory.py` failure and brand memory, plus `propose` diffs (the skill never edits itself).
  - Best-of-N on Weight-3 shots only.
- **M6 Release:**
  - `new_project --formats` and `format_check.py` (a crop is not a re-composition).
  - `a11y_check.py` (flashes, captions, contrast via `theme_check`).
  - `locale_check.py`; rtl `Captions` that break on Urdu punctuation.
  - `release_gate` runs accessibility and localisation on every release.

## Evidence (measured, local)
- Python unit tests and every script `--selfcheck` pass. The kit selfchecks run in Node, and the fixture passes `tsc`.
- Fixtures `ContinuitySmoke` and `UiKitSmoke` (9:16 + 16:9):
  - rhythm and fill PASS against `ui-promo`;
  - 0 flashes;
  - `format_check` scores 0.25 and 0.35 (re-composed), while an ffmpeg centre crop scores 1.00 (FAIL).
- Repeat fixture (`tests/fixtures/memory-repeat`): a logged failure stops the second film.
- An Urdu caption still renders right to left with joined letters.

## Known limitations
- **GitHub CI:** not yet run on this branch (nothing pushed); every check above was run locally on Windows.
- **Flashes:** frame-to-frame approximation of WCAG 2.3.1. The red-flash rule is not checked, and a flash ramped over several frames in steps < 0.1 can slip through.
- **Contrast:** checked on theme colours (`theme_check.py`), not on rendered pixels.
- **Urdu font:** none is bundled. Urdu films need Noto Nastaliq Urdu or Noto Naskh Arabic (OFL) added to `public/fonts`, and `locale_check` fails until they are.
- **Memory guards:** line-by-line regexes. A too-wide pattern can fail a good film; a multi-line pattern never fires.
- **best_of.py:** shows stills only. Motion differences between variants need the Weight-3 strip render (SKILL.md step 8).
- **`VoiceAwareMusic` energy levelling:** verified by selfcheck and one render, not by a listening test.
- **The blind benchmark:** not run. It needs the owner.
