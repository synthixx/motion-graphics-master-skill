# V2 test strategy and results

## Agent host compatibility

The root skill follows the open Agent Skills directory format. CI validates package metadata, the curated installer and
destination mapping for Claude Code, Codex, Gemini CLI and Cursor. This is a structural/package test, not a live test
of each proprietary host application. The historical end-to-end plan-following test was run in Claude Code; Codex,
Gemini CLI and Cursor remain **not live-tested** until a maintainer records a real host session.

The installer test verifies that the root skill payload is copied, `legacy/storymotion/` is excluded, an existing install is
never overwritten without `--update`, and an update keeps a recoverable backup.

What was tested, how, and what actually happened. Benchmark projects live outside the repo (they hold
downloaded media); only the method and numbers are recorded here.

## 1. Script selfchecks (every change)

```
python scripts/plan_check.py --selfcheck      # V1 + V2 plans
python scripts/media.py --selfcheck           # rights, manifest check, credits, file pick
python scripts/mix_check.py --selfcheck       # loudness / dead air / voice-bed gap verdicts
python scripts/ref_study.py --selfcheck
python scripts/voice_check.py --selfcheck
python scripts/new_project.py --selfcheck     # TIMELINE wf() punctuation-insensitive
python scripts/est_timing.py --selfcheck
```

## 2. Benchmarks with real renders

| # | Benchmark | What it proves | Result |
|---|---|---|---|
| B1 | **Documentary Short, B-roll led** (asteroid sample return, 28.5 s, 9 beat-led shots) built end to end with the V2 loop: plan → `media.py search/look/get/check` → build → preview render (`--scale 0.5`) → `mix_check` | the new media + sound stages work on a real topic | plan_check PASS · media check PASS (5 public-domain NASA items, 4 CC0 audio) · first preview **FAIL −22.2 LUFS** (raw TTS too quiet) → voice-leveling step added to `references/sound.md` → re-render PASS (see §4) |
| B2 | **V1 finals, mix baseline**: 3 earlier finished videos run through `mix_check` | the new gate does not fail good work | all PASS: −14.5 LUFS (gap 8.4 LU), −14.1, −14.2 |
| B3 | **Portability**: a smaller model (Haiku) given only SKILL.md + references writes a V2 plan | the instructions are followable without the author | PASS first try (4 lines → 6 shots). It also exposed a doc edit that had silently not landed; fixed |
| B4 | **ref_study on 13 reference reels** (6 motion graphics, 7 before/after) | the profile numbers separate styles | yes: before/after reels show 0 hard cuts, so `changes_per_10s` was added (4.6 and 3.8 vs MG reels' cut-driven pace); 12 of 13 sit at −14 ± 0.4 LUFS → default target |

## 3. Inspection, not only numbers

Every preview was turned into a 1.5 fps contact sheet and read shot by shot against `plan.md`. Fixed from
that reading in B1: footage pillarboxed in its card, a clip running on into an unrelated scene, a blurred
hold, an unreadable Earth blob, an overlapping counter, bar labels too small to read on a phone.
Picture QA caught 6 problems; `mix_check` caught the 7th (loudness) that no still can show.

## 4. B1 final numbers

| Render | Loudness | True peak | Verdict | Fix |
|---|---|---|---|---|
| 1 (raw TTS) | −22.2 LUFS | ok | FAIL | voice `loudnorm` to −14 |
| 2 (leveled voice) | −16.0 LUFS | −0.7 dBTP | FAIL | impact SFX on a word 0.35 → 0.22 |
| 3 | −16.0 LUFS | −1.9 dBTP | **PASS** | — |

Voice-to-bed gap was not measurable (continuous narration, no pause ≥ 0.4 s): the gate reports that
instead of guessing. Each fix went into `references/sound.md`, so the next run avoids both failures.

## 5. Not tested (honest gaps)

- Long-form 16:9 (> 3 min): mode exists in `legacy/guides/modes.md`, no full benchmark.
- Urdu / Hindi or any non-English voice in the V2 loop (no claim of accuracy is made).
- Live runs in Codex, Gemini CLI or Cursor: install paths follow the Agent Skills standard; only Claude
  Code and a Haiku subagent were run.
- Face tracking for talking-head punch-ins: still manual crop keys.
- Pexels provider: code path written and unit-checked, not exercised live (needs a free key).
