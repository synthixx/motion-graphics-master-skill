# V11 M4 · Assets + Audio Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every asset in a project carries a decision record (why this route, which shots use it, its rights), and the music bed follows the track's energy map so loud passages never swamp the voice.

**Architecture:** Extend the existing rights manifest (`media.json`, `scripts/media.py`) with `route` / `used_in` / `why` / `build` fields and two new checks; extend `scripts/beats.py` output with `sections` + `peak`; give `musicBed` (mg.tsx) and `VoiceAwareMusic` (sound.tsx) an optional per-second `energy` curve that levels the under-voice bed. The smoke fixture gets its own `media.json` and CI runs `media.py check` on it.

**Tech Stack:** Python 3.10+ stdlib (+ numpy for beats.py), Remotion 4.0.550 / React 18 / TS, unittest, esbuild selfcheck runner.

**Spec:** `docs/V11_MASTER_PLAN.md` row M4: "Asset decision record (reuse / SVG / code / generate / stock) with the draft's metadata + rights; music beat/energy map driving `VoiceAwareMusic`." Acceptance: "Fixture briefs pass `media.py check`; sync fixtures."

## Global Constraints

- Never push; commit only on `v11/m1-craft-layer`.
- Old manifests keep working: a missing `route` is a WARN, never a FAIL.
- Never weaken existing checks (unknown / NC / missing-credit / missing-file rules stay FAIL, except a `build` entry whose file a build step makes).
- SKILL.md net growth ≤ +4 lines; `tests/test_skill_md.py` stays green.
- media.py stays stdlib-only. `storymotion/` untouched. No reference reel names in the repo.

## Review Focus

1. A manifest written before M4 (no `route`) → `check` still PASSes, with one WARN per entry.
2. `generated` licence with no `source` (tool/model) → FAIL; with a source → PASS plus a terms-review WARN.
3. `--plan` given and an entry tags a shot the plan does not have → FAIL naming the tag.
4. Silent or constant music (`energy` all equal or zero) → `energyGain` returns 1, never NaN/Infinity.
5. A `build` output that is absent → WARN with the command, not FAIL; present → normal rules.

---

### Task 1: Asset decision record in media.json

**Files:** Modify `scripts/media.py`; Test: `tests/test_media.py` (new).

**Interfaces — Produces:**
- `ROUTES = ("reuse", "code", "user", "licensed", "generated", "3d")` (cheapest first: the cost ladder).
- `default_route(lic: str) -> str`: OWN → `"user"`, `"generated"` → `"generated"`, else `"licensed"`.
- `rights("generated")` → known, commercial, modify, no attribution.
- `plan_shots(text: str) -> set[str]`: ids from `^###\s+([A-Z]\d+)\b` (V1 `S1`, V2 `B1`).
- `check(proj, allow_nc=False, plan: str | None = None)`; same return `(errs, warns)`.
- CLI `add … --route R --used-in S1,S2 --why "…" --build "cmd"`; `check --plan plan.md`. `get` records `route: licensed`.

- [ ] Step 1: tests (temp project dirs, real files):
  - `test_old_manifest_warns_missing_route` — entry without route → no errs, a warn containing `no route`.
  - `test_unknown_route_fails` — `route: "magic"` → err containing `route 'magic'`.
  - `test_generated_needs_source` — licence generated, source "" → err containing `generated` and `source`; with source → no errs, warn containing `terms`.
  - `test_plan_tags_checked` — plan text `### S1 · "a"\n### S2 · "b"`; entry `used_in: ["S1","S9"]` → err containing `S9`; entry with `used_in: []` → warn containing `not used`.
  - `test_build_output_missing_warns` — entry with `build: "python gen.py"`, file absent → no err, warn containing `python gen.py`.
  - `test_default_route` — own→user, client→user, cc0→licensed, generated→generated.
  - `test_add_cli_records_route` — run `media.py add public/x.svg --license own --route code --used-in S1 --why w` via subprocess; manifest entry has route code, used_in ["S1"], why "w".
- [ ] Step 2: run `python -m unittest tests.test_media -v` → FAIL (missing names).
- [ ] Step 3: implement in media.py; extend `selfcheck()` with one generated + one route assertion.
- [ ] Step 4: tests + `python scripts/media.py --selfcheck` → PASS.
- [ ] Step 5: commit `media.py: asset decision record (route, used_in, why, build) + plan check`.

### Task 2: Music energy map (beats.py)

**Files:** Modify `scripts/beats.py`; Test: `tests/test_beats.py` (new, skips without numpy).

**Interfaces — Produces:** `energy_map(rms: list[float], min_len=2) -> dict` with `sections: [{start, end, level}]` (level low|mid|high: 3-s moving average divided by its max, < 0.4 low, < 0.75 mid, else high; runs shorter than `min_len` s merge into the previous run) and `peak` (second of the highest smoothed energy). `analyse()` output gains both keys.

- [ ] Step 1: tests: quiet 8 s then loud 12 s rms list → first section `low` ending at 7–9 s, last `high`, `peak` ≥ 8; all-zero list → one section, no crash; 1-s blip in a flat track is merged (no section shorter than 2 s except a whole track shorter than that).
- [ ] Step 2: run → FAIL (no `energy_map`).
- [ ] Step 3: implement; `analyse` adds `**energy_map(rms)`; selfcheck asserts the synthetic track's first section is low.
- [ ] Step 4: tests + `python scripts/beats.py --selfcheck` → PASS.
- [ ] Step 5: commit `beats.py: energy sections + peak`.

### Task 3: VoiceAwareMusic follows the energy map

**Files:** Modify `assets/kit/mg.tsx` (musicBed), `assets/kit/sound.tsx` (VoiceAwareMusic + selfcheck), `tests/remotion-worlds-smoke/selfcheck.mjs`.

**Interfaces — Produces:**
- `energyGain(t: number, energy?: number[]) -> number` in mg.tsx: linear interpolation of `energy` at second `t`; `ref` = median of the positive values; returns `clamp(ref / e, 0.5, 1)` (attenuate loud passages only, never boost); returns 1 for missing / empty / all-zero energy or `e ≤ 0`.
- `musicBed(..., { …, energy?, offset = 0 })`: under-voice level becomes `under * energyGain(t + offset, energy)`; pause level unchanged.
- `VoiceAwareMusic` props gain `energy?: number[]` and `startSeconds?: number` (→ `trimBefore={round(startSeconds*fps)}` and `offset`).
- `soundTrackSelfcheck` asserts energyGain cases; selfcheck.mjs calls it.

- [ ] Step 1: add energyGain assertions to `soundTrackSelfcheck` and import + call it in selfcheck.mjs: flat energy → 1; loud second (4× median) → 0.5 clamp... (exactly `max(0.5, ref/e)`); quiet second → 1; undefined/[]/[0,0] → 1; musicBed with energy at a loud second while speaking < without energy; in a long pause equal.
- [ ] Step 2: `node selfcheck.mjs` → FAIL (energyGain not exported).
- [ ] Step 3: implement.
- [ ] Step 4: `node selfcheck.mjs` → "kit selfcheck ok"; `npx tsc --noEmit` → 0 errors.
- [ ] Step 5: commit `VoiceAwareMusic: energy-levelled bed under the voice`.

### Task 4: Fixture manifest, CI, docs

**Files:** Create `tests/remotion-worlds-smoke/media.json`; modify `.github/workflows/v2-foundation.yml`, `references/asset-factory.md`, `references/sound-studio.md`, `references/modes.md` (music-led line), `SKILL.md` (≤ +4), `CHANGELOG.md`.

- [ ] Step 1: write media.json via `media.py add` for `public/hero-cutout.svg` (own, code), `public/test-tone.wav` + `public/audio/music-bed.wav` + `public/audio/soft-hit.wav` (own, code, build = their generator), `public/audio/voice.wav` (generated, source Kokoro via voice.py, build = the voice.py command).
- [ ] Step 2: `python scripts/media.py check -p tests/remotion-worlds-smoke` after running both generators → PASS (voice.wav absent → WARN only).
- [ ] Step 3: CI: python-selfchecks adds `media.py --selfcheck`, `beats.py --selfcheck`; remotion job runs `generate_audio_fixture.py` then `python3 ../../scripts/media.py check -p .` after the tone step.
- [ ] Step 4: docs — asset-factory.md: routes → decision record + cost ladder + CLI; sound-studio.md + modes.md: `energy`/`startSeconds` from beats.json; SKILL.md pointer; CHANGELOG M4 line. `python -m unittest discover -s tests` → OK.
- [ ] Step 5: commit `M4 fixture manifest, CI and docs`.

## Closing checks

- `python -m unittest discover -s tests -p "test_*.py"` → OK; every touched script's `--selfcheck` → ok; `node selfcheck.mjs` → ok; `npx tsc --noEmit` → 0 errors.
- Render `VisualPlanSmoke` still works (sound kit touched): `npx remotion render src/index.ts VisualPlanSmoke out/vps.mp4 --scale=0.25` → file written.
- Install sync (`python scripts/install_skill.py`), self-review (ledger), report.
