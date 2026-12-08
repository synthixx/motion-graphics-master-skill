---
name: motion-graphics-master
description: Use when someone gives a topic or a script and wants a motion-graphics video, explainer, story Short/Reel or promo (9:16 or 16:9), or asks for "motion graphic video", "animated explainer", "scene plan", "a visual for every sentence", or complains a video looks flat, boring, generic, AI-made, not smooth or not premium. Also when given raw talking-head footage to edit into a creator-style Reel (silence trim, retakes, captions, punch-ins) or a before/after "raw vs edited" showcase for an editing service.
---

# Motion graphics master

The user gives a **topic or a script**. You deliver a premium, non-flat motion-graphics video in Remotion without
asking them anything about motion design. **The visual plan is the product**: one hand-written, verified visual idea
per sentence, all living in ONE world around ONE hero object, timed by the voice. Code comes last.

Channel/brand overlay: if the project has a channel file (voice, CTA, brand, "don't reuse" rules — e.g.
`channels/<name>/STRATEGY.md` or a channel overlay skill), read it first; it wins over defaults here.

**Mode: creator raw → motion edit.** Input is raw talking-head footage, not a script → follow
`references/creator-raw-motion-edit.md` (watch raw → `raw_review.py` best takes + silence cuts → `cut_list.py` →
edit plan → build with `assets/kit/before-after.tsx`). Steps 6–9 below still apply.

## Token discipline (ponytail for video)
- Read a reference file only at the step that names it. Never read all of them up front.
- Scripts do the mechanical work: scaffold, timing, plan check, stills + contact sheet. Don't hand-write what a script does.
- One `src/Film.tsx` world built from the kit (`assets/kit/mg.tsx`). Don't rewrite primitives the kit has.
- Look at ONE labelled contact sheet per QA pass, not single stills. After a fix, re-render only the frames you changed.
- Don't re-read files you just wrote. Don't render the video unless the user explicitly asks; open Studio instead.
- The critic is one cheap subagent (sonnet) with only the sheet, the plan and `references/premium.md`.

## The loop (every step, in order; S = `<skill dir>`)

| # | Step | Do | Gate |
|---|---|---|---|
| 1 | **Script** | Topic → `references/script.md` (facts with 2 sources, hook, ≤ 22 words per line). Script given → keep the words; split one sentence per line into `script.txt`. | every line has one job |
| 2 | **Timing** | Real voice (user's TTS) → `vo.wav` + `words.json` (`{words:[{text,start,end}], lines:[…]}`); run `python S/scripts/voice_check.py vo.wav` (needs numpy, soundfile). No TTS → `python S/scripts/est_timing.py script.txt -o words.json` (placeholder, ~2.6 words/s). | voice_check 0 issues |
| 3 | **Visual plan** | Read `references/visual-devices.md` + `references/plan-format.md`. Write `plan.md`: World/Hero/Look header, then one block per sentence: classify the sentence's meaning → pick a device → write the block by hand. | `python S/scripts/plan_check.py plan.md script.txt` = PASS |
| 4 | **Self-verify on paper** | Score every block on the 5 tests below; any ✗ → redesign that block (not the whole plan), re-run plan_check. | all ✓ |
| 5 | **Assets** | Only real, legal assets: official logos (Simple Icons), real screenshots, licensed photos; otherwise build the object in code. Never emoji, never fake UI or invented numbers. | each asset in the plan exists |
| 6 | **Build** | `python S/scripts/new_project.py <dir> --words words.json [--audio vo.wav] [--node-modules <shared dir>] [--size 1080x1920]`; write `src/Film.tsx`, timing only from `L[i]`, `LE[i]`, `wf('word', n)`. Numbers: `references/premium.md`. | `npx tsc --noEmit` |
| 7 | **Sound** | `references/sound.md`: 4–10 SFX on visual events only, quiet music optional. | volumes in range |
| 8 | **Verify on screen** | `node qa-stills.mjs` (entry/mid/end of every sentence) → `python S/scripts/sheet.py <project>` → look at `out/sheet.jpg` against the plan → fix → re-render changed frames → critic subagent (`references/critic.md`) → fix its top 3. | checklist below all ✓ |
| 9 | **Deliver** | Open Remotion Studio (`npx remotion studio`), give the link + what to check. The user renders. | Studio plays |

## Fast lane: run the slow parts in parallel (same quality, ~half the wall time)
| Lane | What runs | Joins at |
|---|---|---|
| A, background | the voice (TTS + alignment is the slowest step: minutes) starts as soon as `script.txt` exists | step 8: copy `vo.wav` + `words.json` into `public/audio/`, re-run qa-stills |
| B, you | plan → plan_check → `est_timing.py` → `new_project.py` → `Film.tsx` built on the estimated timing | — (timing is keyed to `L`/`LE`/`wf`, so the real voice drops in unchanged) |
| C, one cheap subagent (sonnet) | SFX files, `publish.md`/captions, channel log rows; never `src/` | step 7 |
| D, background subagent | the critic, while you open Studio | step 9 |
Never split the plan or `Film.tsx` across workers: one hand keeps one world coherent. `qa-stills.mjs` renders 3 stills at once
(`QA_JOBS`); a re-pass after a fix takes ~15 s, so check the full sheet every pass instead of guessing.

## The 5 tests every sentence's visual must pass (step 4 and again on the sheet)
1. **Mute test**: with the sound off, a stranger can say the sentence's point from the middle frame.
2. **Show HOW, not THAT**: the picture shows the mechanism, change or comparison, not just a label or a logo.
3. **One focal object**, big (50–80 % of the width), everything else quiet. Two or more focal points = redesign.
4. **Chained**: it grows out of the previous frame (morph, camera travel, match, background flip). Max 2 cold cuts per video, only as a punch.
5. **Not flat**: ≥ 3 depth layers (field → object with real shadow → words/foreground), a material (paper, glass, metal, light), a purposeful camera or object move, then a hold.

## What the visual plan must avoid (seen in agents without this skill)
| Failure | Instead |
|---|---|
| 4–6 things in one sentence (date ticker + silhouette + map + chart + stamp) | one device per sub-beat, one focal object at a time |
| Wipes/flashes/scatters between every scene, disconnected sets | one world + a hero object that travels; camera moves between places |
| On-screen text repeating the voice ("BIGGEST TOY COMPANY") | 1–5 spoken words, blur-in on the word, one keyword restyled; the picture carries the rest |
| Same move every scene ("slow push on each") | vary the device and the transition; nothing 3× in a row |
| Decoration: dust, confetti, risers, chimes, "#1 badge", spring on everything | every move shows cause, change, place, amount or state; easing by purpose |
| Times guessed ("0–3.5 s"), fonts that aren't installed, unverified facts | timing from `words.json`; kit fonts or loaded fonts only; facts with 2 sources |

## QA checklist (step 8)
- [ ] every sentence's middle frame shows its planned picture; the 5 tests pass on the sheet
- [ ] hero object visible and continuous; ≤ 2 cold cuts; no transition or device 3× in a row
- [ ] focal object fills 50–80 % width; nothing clipped/overlapping; text inside safe zone (9:16: y 240–1600, x 60–1020)
- [ ] words appear when spoken (check 3 sentences); keyword restyled; fonts loaded, no fallback
- [ ] fast moves blurred, then hold ≥ 15 f; no linear easing except tickers/progress
- [ ] SFX only on events, 0.15–0.35 volume; music ≤ 0.09; no two hits on one frame
- [ ] critic's top 3 fixed; `npx tsc --noEmit` passes; Studio plays

## Files
- `references/script.md`: topic → script, facts, hook, CTA. `references/visual-devices.md`: meaning → device catalog (the idea bank).
- `references/plan-format.md`: plan.md template + a real worked example. `references/premium.md`: anti-flat numbers, easing, depth, scale.
- `references/sound.md`: voice gate, SFX, music. `references/critic.md`: the critic subagent prompt.
- `assets/kit/mg.tsx` (EASE, ramp, keys, camAt, Camera with motion blur, Parallax, material(), Shadow, LightSweep, BlurWords, InlineSlot, morphBox, Counter, Ring, Field, Grain, Vignette), `assets/kit/fonts.ts`, `assets/fonts/`, `assets/template/`.
- `scripts/`: `new_project.py`, `est_timing.py`, `plan_check.py`, `sheet.py`, `voice_check.py`, `splice_line.py` (swap one re-voiced line).
  Python 3.10+; `sheet.py` needs Pillow, `voice_check.py`/`splice_line.py` need numpy + soundfile (`uv run --with pillow --with numpy --with soundfile python …` works without installing). Every script has `--selfcheck` except sheet/voice_check/splice_line.
- `references/creator-raw-motion-edit.md`: raw footage → edited Reel / before-after showcase (measured style numbers, treatment menu, layout).
- `assets/kit/before-after.tsx` (CutVideo, CutAudio, Card, Pill, SourceTimecode, DuoCaption, FocusBrackets, flashPunch); fonts add Bebas Neue (DISPLAY) + Instrument Serif italic (SERIF).
- `scripts/raw_review.py` (raw clip → retakes/best take, silence cuts by ear, review.md + cuts.txt), `scripts/cut_list.py` (cuts.txt → edit-time words.json + cuts.json).
