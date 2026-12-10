# V4 plan: from "good motion" to "directed motion"

Study input: [motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) (Apache-2.0). It measures 4,288 moves from
53 frame-accurate recreations of professional launch films, judges ~30 AI films blind, and gates its own render.
Method: craft-anything's study → build → check loop, done by hand (craft-anything itself is a Rust app, not a skill).

## What V3 already does well (keep)
One world + travelling camera, sentence → device plan with a checker, 30 aspect-aware moves, real-asset policy,
voice/mix/motion checks, contact sheet + critic. motionmaxxing has none of: Remotion, 9:16, voice-led documentary,
a move library, plan_check. We keep our engine; we import its *measurements and judgment*.

## Gaps found (theirs → ours), ranked by how much they change the film

| # | Gap | V3 today | V4 change | Where |
|---|---|---|---|---|
| 1 | **Measured eases** | 6 guessed beziers by purpose | 12 curves fitted to pro films (`softLand`, `snapSettle`, `accelExit`, `popOver`, …) + their measured frame counts; old names kept | `mg.tsx` |
| 2 | **Measured durations** | card 14-20 f, camera 14-24 f (guessed) | median move 10 f; entries 12 f, opacity 6 f, blur 7 f, exits 13 f, CTA 6 f; stagger 1-3 f uneven, overlap 0.5 | `premium.md` |
| 3 | **Emphasis budget** | every shot animated alike | `Weight: 1/2/3` per shot, ≤ 25 % are 3, a 3 gets the hold, the size and its own sound | `plan_check.py`, `plan-format.md` |
| 4 | **Idea before world** | World/Hero chosen directly | `Idea:` with 2 rejected alternatives of a different kind; `Hero moment:` (the screenshot frame that gets the hardest work) | `plan_check.py` |
| 5 | **One film system** | implicit | `System:` clock (smooth / twos) + ONE blur grammar (shutter / smear / crisp) + accent meaning | `plan_check.py`, `mg.tsx` (`twos`, `Smear`) |
| 6 | **Camera grammar** | keyframes with one ease | one-frame snap + 0.3-0.6 s tail, constant-octave dive (log-scale), push size by duration (1.25× / 1.4× / 1.5× / 2.4×), micro-drift ≥ 1 px/f | `mg.tsx` (`snapZoom`, `dive`), `premium.md` |
| 7 | **Arrival from oversize** | things pop/grow from 0 | identity objects arrive 1.4-5× and come DOWN; overshoot on < 9 % of moves, late; ONE visible spring per film | `premium.md`, `taste.md` |
| 8 | **Counters** | eased tween of digits | kit `Counter` already steps one value per frame on an ease-out; V4 adds the rule: round for a claim, un-round for data, texture numbers don't count | `premium.md` |
| 9 | **Never-ship list + page chrome lint** | taste table only | "Never ship" list (HUD labels, 01/04 counters, tracked caps, kicker above headline, typed headlines, web-footer endings, invented stats) + `film_lint.py` on `Film.tsx` | `taste.md`, new `scripts/film_lint.py` |
| 10 | **Gates on the render** | dead air > 2 s, end hold 2.5 s | G0 render exists (not blank, moves, length = plan), G2 no flat run > 3 f, G3 end hold ≤ 1.4 s and last shot ≤ 25 %; frames just before each cut saved (where broken transitions hide) | `motion_check.py` |
| 11 | **Transitions by mechanism** | 7 meanings | + carried-object match, effect-becomes-next-scene, container replacement, 4 f flat dip hiding a ground flip, blur-matched cut, mask wipe through glyphs, whip with content change, scale cut, occlusion; plan both sides of every seam; cut on motion | `premium.md` |
| 12 | **Honest seeing** | critic scores the sheet | describe every sheet frame in one sentence before judging; `NOTE.md` delivered with quoted gate numbers, what is real vs illustrative, what to improve; never self-certify | `critic.md`, `SKILL.md` |
| 13 | **Type craft** | blur-in words | act out the ONE key word's meaning once per film; no headline typing; size by role (headline 7-11 % H, hero number 22-29 % H); emphasis by size, not bold; accent on arrival 0.13-0.28 s then ink | `premium.md` |
| 14 | **Press physics** | none | squeeze 2-6 f to ~0.75, target answers 0-1 f later and brightens, slower release, no ripple ring | `premium.md` |

## Not taken (and why)
- GSAP/HTML runtime, hero3d, native-ui: we render in Remotion; our `stage3d.tsx` + moves cover 3D.
- ElevenLabs voice/music, Codex imagegen, brand.mjs URL capture: paid keys or a second engine; our `media.py` + video-shotcraft capture cover it.
- blind_review.py: A/B pages are rarely needed; the user watches Studio.
- precedent.py + 716-row library: used in place if motionmaxxing is installed (SKILL step 3 names the command); not vendored.

## Done when
`plan_check --selfcheck`, `motion_check --selfcheck`, `film_lint --selfcheck`, `moves_catalog --check`,
`new_project --selfcheck` pass; README/SKILL describe V4; credits in `THIRD_PARTY.md`; pushed to main.
