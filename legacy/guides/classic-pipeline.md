# The classic pipeline (voice-led explainers, documentaries, footage edits, Studio and Remotion work)

**The road for every new film is `python S/film/start.py next <film>`** and its cards (`references/steps.md`), also for raw footage (card `edit`) and a voice over 30 s (card `narration`). They use the same brief,
story, stills and film gates. This page is the toolbox behind those two cards, and the whole pipeline when the user asks for Remotion or a classic Studio project by name, or when a project already has a `plan.md` and no `brief.md`.
On the road, take tools from here, not steps: `spec.md` takes the place of `plan.md` and `storyboard.md`, and `scripts/greenlight.py` keeps the yeses. Leave the results where `next` looks:
`words.json`, `out/still_*.jpg`, `out/draft.mp4`, `out/film.mp4` in the film's folder.
A voice-led film may borrow the film engine for its hero shots: render the shot, use the mp4 as footage.
S = the skill's folder. The history documents under `docs/`, most JSON samples in `examples/` and the move gallery are on GitHub only, not in the copy packed for the Claude app.

The user gives a **topic, script, voice-over or raw footage**. You direct and deliver it with the **Synthixx engine**
first (`scripts/engine.py`; Remotion etc. only if asked), no editing questions. **The storyboard is the product**, user-approved: understand the
whole story, cut it into shots by meaning, give every shot a verified visual idea, keep one coherent world, time it
to the voice. Code comes last. Then test what was actually rendered: pictures AND sound.

Overlays: a channel/brand file (`channels/<name>/STRATEGY.md`, an overlay skill) or a `STYLE_PROFILE.md` wins over
defaults here. **Your job is the motion graphics.** Voice, avatars and generated images/video come from other models
or the user; take their output (`vo.wav`, `words.json`, clips) as input.

## Start here: what did the user give? (route, then run the 4 stages)

| Input | A · Script | B · Visual plan | C · Build / D · Check |
|---|---|---|---|
| 1 **topic only** | write it: `references/script.md` (script master) → `script_check.py` PASS | design it: word map + devices (step 3) | same |
| 2 **script** | keep every word; one sentence per line in `script.txt`; run `script_check.py` and only REPORT its notes (never rewrite the user's words without asking) | design it | same |
| 3 **+ visual prompt** (shot notes, "show X here", or a look: "dark neon", "like this site") | keep the words | the user's picture wins over every default here (palette, carrier, captions, cursor): one shot per note, `Source: user`, note copied into `Picture`; self-direct only what it leaves open (`references/motion-language.md` §9) | same |
| 4 **talking head** | transcript = script (`raw_review.py`) | graphics ON the speaker: `references/creator-raw-motion-edit.md` (continuous by default) | same |
| 5 **raw footage / B-roll** | transcript or the user's notes | footage devices + graphics (`references/visual-devices.md` → footage) | same |

**Topic only? Do it all yourself**: never send the user to another chat model. The first three cards of `start.py next` lead from a topic to `script.txt`.

First run `python S/scripts/route.py` with the one primary input; `director.md` says who owns what. Before
creating or resuming a project read `production-orchestration.md` and keep the `production_stages` ledger
(`python S/scripts/pipeline_state.py init|next|set|check|invalidate studio-project.json`): resume from the first
unfinished stage, record real evidence. The structured studio tools (concept routes, Visual Bible, `studio-project.json`,
`visual-plan.json` → `motion-timeline.json`) live in `studio-pipeline.md`; each step below names its part. `plan.md` is the storyboard every film has; the JSON contracts are its machine-readable form, never a second plan.

**Never**: re-voice the user's audio, rewrite a supplied script, or invent a voice, timestamps, a source, a licence, a
measurement or a QA result. A gate that did not run is NOT_RUN, never PASS. Two repair rounds, then stop and disclose.
The Director alone writes `plan.md` and `src/Film.tsx`; specialists (`agents/*.md`) return briefs only.
Default to a light palette (style packs `styles/*.json`) unless the story or the user asks for dark; brand kits win.
**Approval gates (engine)**: write `storyboard.md` (per shot: on screen, real asset, camera move, beat), show it, build only
after the user approves; open the live preview (`engine.py preview`) and encode (`engine.py render`) only after they
watched it and said OK (`engine.py approve --said "<their words>"`, never for them). Never CSS-draw lookalikes of real
products or people, never tune a film to pass a gate, look at real frames first (`references/motion-language.md` §10).

Before stage A, read the nearest `taste/verdicts.md` (project folder, then its parents, else this skill's template):
the user's past reactions beat every default in this skill. Then `python S/scripts/memory.py recall [--brand <name>]`:
failures this studio already rejected (each is a guard) and the brand's colours, fonts and unaltered logo.

## Token discipline
- Read a reference only at the step that names it; scripts do the mechanical work. One `src/Film.tsx` world from the kit
  (`assets/kit/mg.tsx`), ONE contact sheet per QA pass. Don't re-read files you just wrote. Never deliver a render the
  user didn't ask for: open Studio; a small QA preview render for `mix_check.py` is fine.

## The loop (S = this skill's folder)

| # | Step | Do | Gate |
|---|---|---|---|
| 0 | **Direct** | Read the whole input. `modes.md` → `Mode` + `Arc` (mood turns). `Mode: ui-promo` switches on its profile (60 fps, handoffs, eye gates). Reference videos given or a profile exists → `references/style-profile.md` + `REFERENCE_TO_MOTION.md` (`reference_lab.py`, `reference_grammar.py`; `studio-pipeline.md` §0). | mode, arc, profile written in the plan header |
| 1 | **Script** (A) | Topic → `references/script.md` (script master: research with 2 sources, hook patterns, spoken rhythm, the read-aloud pass). Script given → keep the words, one sentence per line in `script.txt`. | `python S/scripts/script_check.py script.txt` PASS (topic) / notes reported (given script) |
| 2 | **Timing** | All-caps names (JARVIS) first go in `lexicon.json` (`python S/scripts/lexicon.py check script.txt`): the TTS says the spoken form, captions keep the display spelling, `lexicon.py vo words.json` fails a spelled-out name. Real voice → `vo.wav` + `words.json` (generate: `voice.py`; align a supplied file: `align.py`; key beats: `beat_map.py`, `studio-pipeline.md` §1) (`{words:[{text,start,end}], lines:[…]}`), `python S/scripts/voice_check.py vo.wav` + `python S/scripts/sync_check.py vo script.txt words.json` (the voice said every script word). No TTS yet → `python S/scripts/est_timing.py script.txt -o words.json` (placeholder). | voice_check 0 issues |
| 3 | **Storyboard** (B) | `python S/scripts/sync_check.py words words.json > wordmap.md` lists content words (names, numbers, action verbs, places) with their time. Use them to anchor meaningful visual events (`on 'word' → what changes`); several words may share one continuous shot, and a cue word does not automatically require a cut. Read `references/motion-language.md` first (V13: carrier object, scene born from scene, camera in every direction, an event every beat, light layouts, cursor only where it acts, real marks, captions off; no visual prompt from the user → `python S/scripts/ideas.py --deals 3` deals carrier/handoff/camera chains to pick from) + `references/visual-devices.md` + `plan-format.md` + `moves.md` (30 ready, aspect-aware heavy moves: 3D camera tours, crash zoom, particles, data, kinetic type; prefer one when its meaning fits; promos and music-led films can be a chain of moves, but a voice-led documentary stays ONE world with a travelling camera and uses moves as sub-beats inside it: measured, the chain moved less) + `references/taste.md` (anti-AI look, Never ship, the default mind) + `art-direction.md` (V6: pick the `Theme` from `themes.json` and change one thing, the `Background` kind, the real `Assets`: every brand the voice says as its real logo via `logo.py`; a process the voice describes becomes a `Flow`/`Loop`/`Stack` diagram). First the **idea**: write three of different kinds, keep one (`Idea: … — rejected: A; B`), name the screenshot-worthy `Hero moment` and the film `System` (clock · blur grammar · accent meaning) and its `Style`, designed for this film with no fixed menu (`references/design-styles.md`: measured directions to start from or mix, and the anti-flat bar every look must pass). Then write `plan.md` with a `Brief` as beat-led shots, each with a `Weight` 1/2/3 (≤ a quarter are 3: emphasis is spent, not spread) (`### B3 · L2 · "…"`, `### B4 · L3-4 · "…"`): split a line with two ideas, hold one picture over lines that share it, vary shot size, name holds. V11 lines: `- Treatment:`, `- Attention:` on Weight-3 shots, `- Handoff:`, and best-of-N `- Variants:` / `- Pick:` on Weight-3 shots only (`best_of.py` sheet, the critic picks; plan-format.md). V12 visual writing: `- Concepts:` (three kinds) + `- Chosen:` on Weight-3 shots, no stock AI imagery (glowing brain, robot head, hologram…), and a line that says something is done shows it happening. Studio productions add five concept routes (`creative-intelligence.md`), a Visual Bible (`visual-worlds.md`, `visual-worlds.md`), `creative-patterns.json`, `studio-project.json` (`studio_check.py`, `storyboard_check.py`) and `visual-plan.json` (`visual_compile.py`): `studio-pipeline.md` §2–3. | `python S/scripts/plan_check.py plan.md script.txt` = PASS + `python S/scripts/sync_check.py plan plan.md words.json` PASS; when using structured `visual-plan.json`, `python S/scripts/pattern_catalog.py --check --plan visual-plan.json --require-patterns` PASS |
| 4 | **Self-verify** | Score every shot on the 5 tests below; any ✗ → redesign that shot, not the plan. | all ✓ |
| 5 | **Media** | Real logos first: `python S/scripts/logo.py <dir> <slugs>` (Simple Icons, unaltered marks + brand colour + credits). Real, legal assets only (rights: `asset-factory.md`); B-roll/photos/SFX/music via `python S/scripts/media.py search|get|add` (`media.md`); every file gets a decision record (`add --route --used-in --why`, cheapest route first: reuse → code → user → licensed → generated → 3d). Otherwise build the object in code. No emoji, fake UI or invented numbers. **Premium heroes/characters:** write the 2-3 image prompts of the Look Lock (A hero sheet, B grounds + parts, C style frame; `ai-asset-sheets.md`), give them to the user, cut the sheet with `python S/scripts/split_sheet.py`; add a `Map:` line per shot (visual kind → motion → review, `motion-choreography.md`). | `python S/scripts/media.py check --plan plan.md` = PASS |
| 6 | **Build** | `python S/scripts/new_project.py <dir> --words words.json [--audio vo.wav] [--size 1080x1920] [--profile ui-promo] [--formats 16x9,1x1]` (extra formats = the same Film re-composed by `useLayout()`, never a crop: `format_check.py narrow.mp4 wide.mp4`) (music-led: `--music m.mp3 --beats beats.json`, see `modes.md`); build the **Hero moment first** and look at its still before the rest; write `src/Film.tsx` from kit + `src/moves/*` with the measured eases `M.*` (landing `M.softLand`, hero `M.snapSettle`, leaving `M.accelExit`; camera `snapZoom`/`dive`/`pushFor`); timing only from `L[i]`, `LE[i]`, `wf('word', n)`, `beatF(n)`. `src/Main.tsx` keeps a slow ambient camera drift on the whole film (holds never go dead); switch it off only for pixel-still UI demos. V6 look kit: `theme.ts` (`themed()`), `bg.tsx` `<Backdrop>`, `captions.tsx` `<Captions>`, `brand.tsx` `<LogoBadge>`/`<Slab>`, `diagram.tsx` `<Flow>`/`<Loop>`/`<Stack>`; move visible objects with `stage3d` `track()` (from rest = in-out, never an ease-out jump); V11 one-take kit: `continuity.tsx` `SharedElement`/`focusKey`/`Orbit`/`Ripple` + `kinetic.tsx` `TypeOn` (`continuity.md`: each hero is born from the previous shot's object). Compiled plans render with `visual-plan-player.ts` + `visual-plan-renderer.tsx` (`visual-rendering.md`). Numbers: `premium.md`. | `npx tsc --noEmit` + `film_lint.py <dir>` + `sync_check.py code plan.md <dir>` + `memory.py check [--brand <name>]` PASS |
| 7 | **Sound** | `references/sound.md` (buses and measured targets in its §5): preserve voice, use `VoiceAwareMusic` for a word-aware music bed (music-led: pass beats.json `energy` + `start` as `energy`/`startSeconds`), and map 4–10 meaningful SFX to visual events with `VisualPlanSoundEvents` (`src`, frame, intent, volume and duration). | volumes in range |
| 8 | **Verify** | Pictures: `node qa-stills.mjs` → `python S/scripts/sheet.py <dir>` → check `out/sheet.jpg` against the plan → fix. Sound: `npx remotion render src/index.ts Main out/preview.mp4 --scale 0.5 --crf 28` (not 0.25: depth reads wrong) → fast loop: `python S/scripts/gates.py . --profile ui-promo --expect <s>` runs every gate below in parallel into one table + `out/gates.json` (repair.py reads it); one by one: `python S/scripts/mix_check.py out/preview.mp4 --words public/audio/words.json` → `python S/scripts/motion_check.py out/preview.mp4 --expect <s>` (gates G0 render exists, G2 no flat run > 3 f, G3 end hold ≤ 1.4 s; motion median ≥ 0.2, no dead air > 2 s) → `python S/scripts/sync_check.py render plan.md words.json out/preview.mp4` (meaningful beat events align to visible changes within ±3 f; do not force a cut for every content word) → `python S/scripts/smooth_check.py out/preview.mp4` (no 1-frame jumps or freezes: the "cards get stuck" look) → promos/UI films: `python S/scripts/rhythm_check.py out/preview.mp4 --profile ui-promo` (still ≤ 35 %, hold ≤ 0.7 s, no cold cut) + `fill_check.py out/preview.mp4 --profile ui-promo` (focal fill median ≥ 0.6, ≤ 20 % small frames: no small card on a void) + `depth_check.py out/preview.mp4 --profile ui-promo` (camera travels ≥ 35 %, parallax ≥ 60 % of samples: not flat; V13: flat slides ≤ 35 %, one direction ≤ 20 %, glide ≤ 0.75 s: not a scroll; world recipe in `references/taste.md`) → reference given: `python S/scripts/bar_check.py ref.mp4 out/preview.mp4` and look at its board → style frame (Look Lock C) given: `python S/scripts/style_match.py style.png out/stills/*.png --board out/style_board.jpg` PASS. Describe every sheet frame in one sentence before judging. Fast moves hide problems BETWEEN stills: for each Weight-3 shot render its range small and tile it (`npx remotion render src/index.ts Main out/r.mp4 --frames=<a>-<b> --scale 0.25` → `ffmpeg -i out/r.mp4 -vf fps=8,scale=320:-1,tile=6x4 out/strip.jpg`) and check overlaps, pops and the handoff. Layout (V12): tag headlines, captions, the focal and badges with `qa(id, kind)`, run `node qa-layout.mjs` → `python S/scripts/layout_check.py out/layout.jsonl` (nothing cut by accident, no text in the platform UI margins, no caption or badge on the focal, V13: a cursor in ≤ 50 % of the film). Any failed gate → `python S/scripts/repair.py release-gate.json --layout out/layout.jsonl`: defects with frame ranges and a fix each; fix only those, re-run; round 3 = stop and disclose. Then `qa_check.py out/final.mp4 --beats beats.json` (render hash), meaning check (`critic.md`), the creative critic + polish pass (`critic.md`, `critic_check.py`). The critic must score the exact MP4 using the `render_sha256` in `qa-report.json`, with frame/timestamp evidence for all 10 categories. Finish with `python S/scripts/release_gate.py --video out/final.mp4 --project project.json --beats beats.json --script script.txt --words words.json --sound-plan motion-timeline.json --critic critic-report.json --project-root .` (promos: `--profile ui-promo`); it also runs `a11y_check.py` (≤ 3 flashes/s; captions only with `--captions`, when the user asked) and `locale_check.py` (Urdu/RTL: rtl, a font with the glyphs, no per-letter split) and reports technical and creative verdicts separately; missing gates stay NOT_RUN and the project is not release-ready. | checklist below all ✓ |
| 9 | **Deliver** | Open Remotion Studio (`npx remotion studio`), give the link, what to check, `NOTE.md` (honest report with the printed numbers, `critic.md`); when the user reacts, append one line per reaction to that `taste/verdicts.md` (format in `taste/verdicts.md`) and `python S/scripts/media.py credits` for the description. A rejection that a pattern can catch becomes a guard: `memory.py log --what … --where plan|code --pattern … --fix …`; `memory.py propose` turns lessons seen in two films into a diff for the owner (the skill never edits itself). The user renders (or `render.py --composition Main --out out/final.mp4`, chunk-resume). | Studio plays |

Speed: start the voice (slowest step) in the background as soon as `script.txt` exists and build on `est_timing.py`
times; the real `words.json` drops in unchanged because everything is keyed to `L`/`LE`/`wf`. A helper may fetch
media or write captions in parallel, but ONE hand writes the plan and `Film.tsx`.

## The 5 tests every shot must pass (step 4 and again on the sheet)
1. **Mute test**: with the sound off, a stranger can say the shot's point from its middle frame.
2. **Show HOW, not THAT**: the picture shows the mechanism, change, comparison or real evidence, not a label or logo.
3. **One focal object**, big (50–80 % of the width), everything else quiet.
4. **Connected**: prefer a motivated hand-off (object, direction, camera, light or shape) when it strengthens continuity. Use a hard cut when the story needs one; do not enforce a fixed cut quota.
5. **Designed space**: use depth, material response, shadow and purposeful movement where they serve the idea. A deliberate 2D editorial frame, face, photo or quote can pass when its hierarchy and timing are intentional; do not add fake layers just to satisfy a count.

## What the storyboard must avoid
| Failure | Instead |
|---|---|
| exactly one visual per sentence, every shot the same length | shots by meaning: split, merge, hold; vary length and size |
| 4–6 things in one shot | one device per sub-beat, one focal object at a time |
| random wipes/flashes, disconnected sets | one world (or one per sequence) + transitions that carry meaning |
| a camera that only scrolls or falls one way; a glide where nothing lands; a cursor in every scene; heavy glass on every card | V13 `references/motion-language.md`: a carrier object morphs scene into scene, the camera zooms/dives/orbits, something lands every beat, the cursor only where it acts, light layouts |
| on-screen text repeating the voice | 1–5 spoken words, one keyword restyled; the picture carries the rest |
| stock motion-graphics clip-art: film-strip cards, play triangles, image-placeholder icons, coins/$, gears, keys for "API", lightning, particle/confetti bursts | the real thing from the story (a frame, a photo, the product's own UI) or the film's own material |
| every word blurs or rises in, everything starts together, the same 0.08 s stagger | words cut on; a lead and uneven reactions; durations from distance (`durFor`) |
| stock clip that shows the topic, not the beat | an action query, a better clip, or build it in code |
| motion on everything, mood change every line | holds; mood turns only at the Arc's turns |
| guessed times, uninstalled fonts, unverified facts, unclear licences | `words.json`, kit/loaded fonts, 2 sources, `media.py check` |
| the "AI look": blue-cyan / purple-pink gradients, glow on everything, colourful smoke | grounded palette, quiet ground, glow only on light sources (`references/taste.md`) |
| flat slides: small centred text on an empty frame (motion median < 0.2) | a library move: camera travel in 3D, crash zoom, particles, data that draws itself |
| a flat or default background; random colours; one default font everywhere | a theme (60-30-10, contrast-checked), a designed `Backdrop` with light behind the subject, a display + text font pair (`art-direction.md`) |
| captions nobody asked for, or a caption band at the top | V13: captions OFF by default (the picture's kinetic type carries the words); only when the user asks: `Captions` low-centre, ≤ 3 words + `release_gate.py --captions` |
| a brand or app named but not shown, drawn as a generic icon or typed as a text badge | its real mark: `logo.py` (Simple Icons) or `logo.py <dir> --site <domain>` (its own site) → `LogoBadge` |
| a process explained as floating cards | a `Flow` / `Loop` / `Stack` diagram whose edges carry flowing dots on the verbs |
| cards that jump or "stick": ease-out from rest, blur toggled on a threshold, a stop inside a move | `track()` in-out from rest, blur ramps, `smooth_check.py` ≤ 2 spikes, 0 freezes |

## QA checklist (step 8)
- [ ] every shot's middle frame shows its planned picture; the 5 tests pass on the sheet
- [ ] hero/world continuous; ≤ 2 cold cuts; no device or transition 3× in a row
- [ ] focal object 50–80 % width; nothing clipped/overlapping; text in the safe zone (9:16: y 240–1600, x 60–1020)
- [ ] words appear when spoken (check 3 shots); keyword restyled; fonts loaded (no "font failed" in the console)
- [ ] one blur grammar (shutter / smear / crisp); landings ease out, exits ease in; overshoot rare, one visible spring max; identity objects arrive from oversize
- [ ] Weight-3 shots are visibly bigger/longer with their own sound; `film_lint.py` PASS (no page chrome, no emoji, deterministic)
- [ ] `mix_check.py` PASS (−14 ± 2 LUFS, true peak ≤ −1 dBTP, voice ≥ 8 LU over the bed); SFX on events only
- [ ] `motion_check.py` PASS (G0/G2/G3 + motion); greyscale middle frame still reads (`references/taste.md`)
- [ ] theme passes `theme_check.py`; ground is a `Backdrop`, not flat; no captions unless asked; every named brand shows its real mark; `smooth_check.py` PASS
- [ ] `media.py check --plan plan.md` PASS; critic's top 3 fixed + polish pass; `npx tsc --noEmit` passes; Studio plays

## When the agent can't do something
| Missing | Do instead |
|---|---|
| image input | build the sheet anyway; tell the user the visual review was skipped and what to look at in Studio |
| subagents | run the critic prompt yourself after the sheet, before re-reading the plan |
| network / API key | local or user files (`media.py add`), or build the picture in code; say which shots changed |
| TTS / voice | `est_timing.py`; tell the user the timing is a placeholder |
| Chrome for Remotion | `npx remotion browser ensure`; if that fails, report the exact error, don't fake QA |

## Files
- ``: `continuity.md` (V11 one-take handoffs), `studio-pipeline.md` (structured studio tools per loop step), `production-orchestration.md` (role hand-offs, stage ledger and approval gates), `creative-patterns.json` (50 semantic design blueprints; validated by `scripts/pattern_catalog.py`), `references/motion-language.md` (V13: how pro motion moves; read first), `art-direction.md` (V6: theme, type, ground, captions, logos, diagrams, reference bar, smoothness), `moves.md` (generated move catalog), `references/taste.md` (anti-AI look), `modes.md` (mode + mood routing, music-led), `references/script.md`, `plan-format.md` (V2 shots + V1), `references/visual-devices.md`
  (meaning → device; footage devices), `premium.md`, `references/sound.md`, `media.md` (B-roll, SFX, music, rights),
  `ai-asset-sheets.md` (Look Lock: 2-3 AI images = heroes, grounds, style frame; prompts, resolution gate), `motion-choreography.md` (visual kind → motion recipe → review), `references/style-profile.md` (learn a look from references), `critic.md`, `references/creator-raw-motion-edit.md` (raw footage, before/after).
- `assets/kit/mg.tsx` (EASE, measured eases `M` + `MF` frames, `twos`, `snapZoom`, `dive`, `pushFor`, `Smear`, ramp, keys, camAt, Camera, Parallax, material, Shadow, LightSweep, BlurWords, InlineSlot,
  morphBox, Counter, Ring, Field, Grain, Vignette, musicBed), `look.ts` (LOOKS, useLayout: 9:16/16:9 safe zones + type scale),
  `fx.tsx` (ShaderField, Swarm particles, DrawPath, morphPath, InkReveal, FastBlur, fitFont), `stage3d.tsx` (3D camera = pose⁻¹),
  `kinetic.tsx` (Kinetic, WordSwap), V6: `themes.json` + `theme.ts` (14 looks), `bg.tsx` (Backdrop ×6, Reveal, Dither), `captions.tsx` (7 styles), `brand.tsx` (LogoBadge, ImgBadge, Slab), `diagram.tsx` (Flow, Loop, Stack), `stage3d.tsx` `track()`, `moves/` (30 moves), `before-after.tsx`, `fonts.ts` (`useFonts()`), `assets/fonts/`, `assets/template/`.
- `gallery/lab`: every move as `<id>-v` / `<id>-h`; `node gallery/lab/stills.mjs <ids> auto:4` → contact sheets. `gallery/index.html`: browse the moves.
- `scripts/`: `pipeline_state.py` (11-stage resumable ledger), `pattern_catalog.py` (creative blueprint validator), `new_project.py`, `est_timing.py`, `plan_check.py`, `sheet.py`, `voice_check.py`, `splice_line.py`,
  `media.py`, `mix_check.py`, `motion_check.py`, `film_lint.py`, `script_check.py`, `sync_check.py`, `beats.py`, `moves_catalog.py`, `ref_study.py`, `raw_review.py`, `cut_list.py`, V6: `theme_check.py`, `logo.py`, `smooth_check.py`, V11: `rhythm_check.py` (rhythm vs genre profile), `fill_check.py` (focal fill vs profile), `bar_check.py` (numpy + Pillow), `shot_find.py`, `split_sheet.py` + `prep_cut.py` (asset sheet → cut-outs), `style_match.py` (film vs style frame), V12: `lexicon.py` (display vs spoken words), `layout_check.py` (rendered-frame composition), `repair.py` (gate → defect ledger). Python 3.10+ and ffmpeg; extras:
  `sheet.py` Pillow; `voice_check`/`splice_line` numpy + soundfile; `ref_study` numpy + Pillow; `raw_review`
  faster-whisper + numpy (`uv run --with … python …` works without installing). Most have `--selfcheck`.
- Deeper study (optional): if the `motionmaxxing` skill is installed, its `motion.md`, `transitions.md`
  and `type.md` hold the full measured tables behind `premium.md`, and `python3 <motionmaxxing>/scripts/precedent.py
  query --beat proof --content ui --text "<what the shot shows>"` returns precedent rules for one shot. Its runtime is
  GSAP/HTML: borrow numbers and judgments, keep building in Remotion here.
