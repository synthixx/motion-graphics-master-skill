# V11 master plan — Autonomous Motion Design Intelligence Studio

Status: locked target architecture (2026-12-17). Built milestone by milestone; nothing below is "shipped" until its
gate has real evidence. Merges the owner's V11 draft (12 intelligence systems, constitution, scorecard) with the
V6.1 audit and reference study, and fixes the draft's ordering problem.

Executable plans live in `docs/superpowers/plans/`. M1-A: [2026-12-17-v6.1-phase1-continuity-engine.md](superpowers/plans/2026-12-17-v6.1-phase1-continuity-engine.md).

## 1. North star

An autonomous studio that understands the script, designs an original visual concept per meaningful beat, builds
custom assets, animates objects/camera/type with intent, connects everything into one visual world, critiques the
**actual render** and repairs it, then delivers MP4s, the editable project, a QA report and a learning record.

Three laws, in order: **Design before animation. Animation with intention. Critique with evidence.**

The five problems it must solve: (1) the agent does not know *which* visual a sentence needs; (2) visuals lack concept
and art direction; (3) scenes are disconnected; (4) assets are generic or unrelated; (5) self-critique does not yet
reliably raise quality.

## 2. Audit of the current skill (main @ f00cb7d) — why output is flat

| # | Finding | Evidence |
|---|---|---|
| A1 | **Process outweighs picture.** Validators ≈ 5,810 lines, references ≈ 1,970, the whole render kit ≈ 2,324. Versions added gates and docs, few better-looking primitives. | `wc -l scripts/*.py references/*.md assets/kit/*` |
| A2 | **SKILL.md stacks four overlays** (V2, V3, V4, V6), each "takes precedence". | `SKILL.md` 35–112 |
| A3 | **All 9 visual-plan render kinds enter by the same fade-up** (`opacity: p` + `translateY(24–34px)`), text 26–36 px on a 1080 px frame. | `assets/kit/visual-plan-renderer.tsx` 158–324 |
| A4 | **Fake UI**: `DeviceFrame` draws grey bars as screen content. No real-fidelity app chrome exists. | same file 241–266 |
| A5 | **No object continuity**: `morphBox` exists but nothing uses it; `MorphChain` morphs abstract shapes; V4 doc admits hand-offs are unimplemented. | `mg.tsx` 143–153, `docs/V4_MASTER_BUILD.md` |
| A6 | **No display-scale caret type-on** that becomes UI. | `kinetic.tsx` |
| A7 | **30 fps default**; references are 60 fps. | `new_project.py` |
| A8 | **No genre rhythm profiles**; a promo can pass every gate while half static. | `motion_check.py` |
| A9 | **Gates measure pixels, not design** (no fill, type scale, fade-up, continuity checks). | `qa_check.py`, `smooth_check.py` |
| A10 | **Versioning unclear**: V5/V6 on branches, no tags. | `git branch -r` |

Keep: measured eases `M.*`, `FastBlur`/`CameraMotionBlur`, word timing `L/LE/wf`, `themes.json`, `logo.py`, the 30
moves, the production ledger, honest NOT_RUN reporting, `storymotion/` untouched.

## 3. Reference study — @themilesholden (12 reels, private, outside the repo)

All 15 s, 1080×1920, 11/12 at 60 fps, made by an AI agent from sketches — proof the bar is reachable with the right parts.

| Metric (11 UI reels) | Range | Typical |
|---|---|---|
| Cold cuts / 15 s (calm frame → new picture) | 0 in all 12 | 0 |
| Motion-masked cuts (cut at the peak of an accelerating move) | 0–3 | 0 |
| Still frames | 6–32 % | ~10 % |
| Longest hold | 0.18–1.22 s | ~0.3 s |
| Median move | 0.34–1.65 s | ~0.6 s |

Measured with `scripts/rhythm_check.py --crop 570:1008:432:450`: 10/12 pass `ui-promo`; the two fails are one 1.2 s hold and one 30 fps reel.

Grammar: **G1** one-take; a cut, when used, is hidden at the peak speed of an accelerating move (`M.crashOut` into the cut), never from a calm frame · **G2** shared-element morph chain (icon → composer → card → bubble) · **G3** caret type-on at
display scale, last word emphasised · **G4** real-fidelity UI with believable content · **G5** rich branded ground,
colour shifts per act · **G6** glass + large soft shadows + context layer · **G7** orbiting satellites pulled into the
hero with motion blur · **G8** push-in to the active element, pull-back to context · **G9** blur only on fast moves,
ripple on press · **G10** logo bookends · **G11** photoreal product macro push.

## 4. Corrections to the V11 draft

| Draft said | Problem | Now |
|---|---|---|
| Phase order P1 Creative → … → P4 Design → P6 Motion | The cause of flat video (A3–A6) is fixed only at phase 5–7 of 12; nothing visibly improves for months. | **Picture first**: M1 Craft layer, M2 Eyes, then the brain upgrades build on parts that look good. |
| 12 systems, 9 new schemas, 8 agent folders | Repeats A1: more JSON and process, same renderer. Much already exists (table §5). | Upgrade existing systems; a new schema only when a primitive or check needs it. |
| New tree `engines/ kits/ agents/ memory/` | Breaks installer, CI paths, every SKILL.md reference; zero visual gain. | **Keep the current tree.** New kit files go in `assets/kit/` (sub-folder `assets/kit/ui/`). |
| 30 benchmark briefs (10 genres × 3) | 90 blind videos per comparison is unreviewable by one owner. | **4 briefs** (UI promo, explainer, kinetic type, data). Grow only after M2. |
| Agent swarm, self-evolution, best-of-N early | Complexity on top of weak parts; the draft itself ranks them last. | M5, and only what a benchmark proves. |
| "20× design upgrade" | Unmeasurable claim. | Measured gates: rhythm, fill, type scale, blind owner preference. |

Kept from the draft as binding: the constitution (§7), the critic repair format (location · cause · fix · severity ·
regression checks), bounded repair, material-aware motion, motion restraint, grapheme-safe Urdu/RTL, multi-format
re-composition (not centre crop), separate technical vs creative release verdicts.

## 5. The 12 systems mapped onto the repo

| V11 system | Exists today | Milestone that upgrades it |
|---|---|---|
| 01 Creative intelligence | `references/creative-intelligence.md`, `creative-patterns.json`, `beat_map.py` | M3 |
| 02 Reference intelligence | `reference_lab.py`, `reference_grammar.py`, `REFERENCE_TO_MOTION.md` | M3 (+ `rhythm_check --crop` from M2) |
| 03 Visual storytelling | `visual-devices.md`, `plan-format.md`, `storyboard_check.py` | M3 |
| 04 Design intelligence | `art-direction.md`, `themes.json`, `look.ts` layouts | **M1** (type scale, entrances) → M3 (composition solver) |
| 05 Asset intelligence | `asset-factory.md`, `media.py`, `logo.py`, `split_sheet.py` | M4 |
| 06 Motion intelligence | `mg.tsx` eases, `motion-spec.ts`, 30 moves | **M1** |
| 07 Continuity | `MorphChain`, unused `morphBox` | **M1** |
| 08 Audio | `sound-studio.md`, `mix_check.py`, `voice.py`, `align.py` | M4 |
| 09 Production | `render.py`, `pipeline_state.py`, `release_gate.py` | M6 |
| 10 Critic | `critic.md`, `critic_check.py`, `smooth_check.py`, `motion_check.py` | **M2** |
| 11 Memory | `taste/verdicts.md` | M5 |
| 12 Orchestration | `director.md`, `studio-director.md`, `references/agents/*.md` | M5 |

## 6. Milestones

| M | Deliverable | Gate (evidence, not claims) |
|---|---|---|
| **M0 · Baseline** | Tag current main `v6.0`; record existing fixture outputs. | Tag exists; CI green on main. |
| **M1 · Craft layer** (systems 04, 06, 07) | **A** `assets/kit/continuity.tsx`: `SharedElement`, `stateOpacities`, `focusKey`, `orbitPos`/`Orbit`, `Ripple`; `TypeOn` + `graphemes` in `kinetic.tsx`; 60 fps `ContinuitySmoke` fixture (9:16 + 16:9). **B** `assets/kit/ui/`: `Window`, `Composer`, `MessageBubble`, `Notification`, `SearchBar`, `Dock`, `Cursor`, `AppIcon` with real content props; `DeviceFrame` bars replaced. **C** material motion presets `MAT` (heavy, glass, chip, paper, metal, type → duration multiplier + ease) per draft §8.2; renderer kinds enter by scale-from-source instead of fade-up; display type scale in `look.ts`. | Selfchecks + typecheck PASS; fixtures render; `rhythm_check --profile ui-promo` PASS on `ContinuitySmoke`; no `translateY((1-p)*` fade-up left in the renderer; owner looks at contact sheets. |
| **M2 · Eyes** (system 10) | `scripts/rhythm_check.py` (still %, longest hold, moves, cuts, fps; profiles); `fill_check.py` (focal bbox width on shot middles); `film_lint` rule for fake UI; critic report gains the draft's repair format; release gate reports technical and creative verdicts separately. | Each checker `--selfcheck` + unittest; calibrated on the private reference set (Dgs-5enR-w- still ≈ 26 %). |
| **M3 · Brain** (01, 02, 03, 04) | Treatment selection (typography / object / UI / data / environment / character / abstract) and attention design (first look, second look, payoff) in `plan-format.md`; **Handoff** column + continuity graph; genre profiles `ui-promo`/`explainer`/`documentary` in `modes.md`; `new_project.py --profile ui-promo` → 60 fps; one SKILL.md flow replacing the four overlays (≤ 140 lines). | `plan_check.py` handoff rule selfcheck; SKILL.md line count; install selfcheck. |
| **M4 · Assets + Audio** (05, 08) | Asset decision record (reuse / SVG / code / generate / stock) with the draft's metadata + rights; music beat/energy map driving `VoiceAwareMusic`. | Fixture briefs pass `media.py check`; sync fixtures. |
| **M5 · Studio** (11, 12) | Failure + brand memory next to `taste/verdicts.md`; best-of-N on Weight-3 shots only; proposals as diffs, never self-promoted. | Repeat fixture shows a logged failure prevented. |
| **M6 · Release** (09) | Multi-format re-composition, Urdu/English localisation checks, accessibility (flash, contrast, captions), tag `v11.0`. | 4-brief blind benchmark: owner prefers V11 over v6.0 on ≥ 3/4; technical gates PASS. |

## 7. Constitution (the skill may never change these itself)

1. Supplied identity, logo and brand assets are not altered without approval.
2. No unsupported claims. 3. Rights-unclear assets are never called licensed.
4. Benchmarks and fixtures are never silently removed or weakened.
5. Approved scenes are not damaged by unrelated revisions. 6. The generator is never its own sole judge.
7. Failed renders are never declared successful. 8. Repair iterations are bounded (max 3, then disclose).
9. Working features are preserved; `storymotion/` is not modified without inspection.
10. Destructive git operations need owner approval. 11. Every release publishes known limitations and evidence.
12. **Fewer rules, better parts**: a milestone may not grow SKILL.md by more than 4 lines without removing lines.

## 8. Scorecard (critic, M2)

Creative concept 15 · Composition & art direction 15 · Typography 10 · Asset quality 10 · Motion craft 15 ·
Continuity & storytelling 10 · Rhythm & pacing 10 · Audio 5 · Technical 5 · Brand/content fidelity 5.
Initial weights, not a definition of beauty. Technical and creative verdicts are reported separately; both must pass.

## 9. Non-goals and risks

- No new 3D dependency; G11 stays on the pinned `ThreeHero` path or supplied renders.
- No reference footage, layouts or brand content enters the repo; numbers and grammar only.
- 60 fps doubles render time → only `ui-promo` defaults to 60; `render.py` resumes chunks.
- Brand UI recreation → generic chrome styled per brand, marks unaltered via `logo.py`; commercial use needs the
  owner's rights check.
