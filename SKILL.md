---
name: motion-graphics-master
description: Use when someone gives a topic, a script, a voice-over or raw footage and wants a finished video - motion-graphics explainer, documentary or history story, product promo, story Short/Reel, talking-head or interview edit (9:16 or 16:9) - or asks for "motion graphic video", "animated explainer", "scene plan", "storyboard", "B-roll", "make it look like this reference", or complains a video looks flat, boring, generic, AI-made, not smooth or not premium. Also for a before/after "raw vs edited" showcase for an editing service, and for building a reusable style profile from reference videos.
license: MIT
compatibility: Agent Skills standard (Claude Code, Codex, Gemini CLI, Cursor…). Needs a shell, Node 18+ (Remotion 4), Python 3.10+, ffmpeg. Image input recommended for QA. No paid API required.
---

# Motion graphics master

The user gives a **topic, script, voice-over or raw footage**. You direct and deliver the video in Remotion without
asking them editing, storyboard, sound or motion-design questions. **The storyboard is the product**: understand the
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
| 3 **script + visual prompt** (per-sentence notes, a shot list, "show X here") | keep the words | the user's notes ARE the plan: one shot per note, `Source: user`, copy the note into `Picture`; design only what the notes leave open | same |
| 4 **talking head** | transcript = script (`raw_review.py`) | graphics ON the speaker: `references/creator-raw-motion-edit.md` (continuous by default) | same |
| 5 **raw footage / B-roll** | transcript or the user's notes | footage devices + graphics (`visual-devices.md` → footage) | same |

Before creating or resuming a project, read `references/production-orchestration.md`. Also read `references/REFERENCE_TO_MOTION.md` when references, visual style or shot design matter; validate completed timestamped annotations and generate a reusable visual grammar with `python S/scripts/reference_grammar.py <profile.json> --summary-out <grammar.json> --markdown-out <STYLE_GRAMMAR.md>`. Run `python S/scripts/film_lint.py <project>` on visible film copy; resolve findings or add a same-line `film-lint: allow RULE_ID -- reason` exception only when intentional. This linter is a mechanical guard, never a creative-quality approval. Keep the ordered `production_stages` ledger in `studio-project.json`: run `python S/scripts/pipeline_state.py init studio-project.json` for older projects, then use `next`, `set`, `check`, and `invalidate` after each stage or upstream change. Record real evidence, explicitly explain `not_run` stages, resume from the first unfinished stage, and never mark final delivery passed before user approval.

Before stage A, read the nearest `taste/verdicts.md` (project folder, then its parents, else this skill's template):
the user's past reactions beat every default in this skill.


## V2 autonomous studio overlay (takes precedence for new runs)

For every new request, first run `python S/scripts/route.py` with the one primary input. Read
`references/director.md` and follow its ten stages. The user's input wins: supplied voice owns timing;
a supplied script is preserved word-for-word; optional script alongside voice corrects display spelling only.
Topic-only work may be drafted and researched automatically; after the script exists, run `python S/scripts/voice.py script.txt --voice am_liam` to synthesize and align. This requires Kokoro, faster-whisper, soundfile, numpy and ffmpeg locally. Do not invent a voice file or timestamps.
For supplied voice files, run `python S/scripts/align.py vo.wav --script script.txt -o words.json` (omit `--script` if none). If local Kokoro/TTS or alignment is unavailable, report the exact missing capability and produce only a
clearly labelled animatic/plan, never a fake finished voice.

After real `words.json` exists, run:
```bash
python S/scripts/beat_map.py words.json --fps 30 -o beats.json
python S/scripts/beat_map.py words.json --fps 30 -o beats.json --check-plan plan.md
```
Review candidates: names, numbers, objects, change actions and contrast words. The checker is intentionally
conservative and can flag false positives; add `Ignore: <word> — <reason>` to the plan only when it is not
a meaningful spoken beat. Pixel change is not proof of semantic correctness: inspect the actual shot and
verify the right object/action, not merely that something moved.

Use `references/agents/*.md` for narrow specialist briefs. The Director alone owns `plan.md` and
`src/Film.tsx`. Choose a style pack from `styles/*.json` by topic mood and audience; default to a light
palette unless the story or user explicitly calls for a darker look. Brand kit values override the pack.

For final delivery, use `python S/scripts/render.py --composition Main --out out/final.mp4` from the
Remotion project when chunk-resume is useful. It requires the Remotion CLI and ffmpeg. Run
`python S/scripts/qa_check.py out/final.mp4 --beats beats.json` for metadata and pixel-change evidence,
then the existing visual, sync, smoothness and sound checkers. A pixel-change pass never replaces visual QA.
Attach `captions.srt` and a thumbnail only when actually generated.

Implementation status and phase gates: `docs/V2_IMPLEMENTATION_STATUS.md`. Do not describe the full v2
vision as shipped until all four phase gates pass on topic, script and user-voice fixtures.

## V3 Autonomous Creative Studio overlay (takes precedence after V2 routing)

For new films, use `references/studio-director.md` as the production order. Before writing scene code:
1. Read `references/creative-intelligence.md`; create five distinct concept routes, score each, select one and record at least two rejected routes.
2. Read `references/visual-bible.md`; lock palette, type, materials, lighting, camera, depth, motion personality, ground, captions and transitions.
3. Read `references/visual-worlds.md`; select 2D, 2.5D or selected 3D per scene. Use `assets/kit/worlds.tsx` for deterministic 2D/2.5D staging foundations. Do not add a 3D dependency without matching Remotion versions and a verified render fixture.
4. Create a machine-readable `studio-project.json` following `schemas/studio-project.schema.json`. The manifest is the source of truth; the human-readable plan is its production view.
5. Map every retained key beat to a timed storyboard event and run:
```bash
python S/scripts/studio_check.py studio-project.json
python S/scripts/storyboard_check.py beats.json studio-project.json --tolerance 3
```
6. Track every external asset's source and licence using `references/asset-factory.md`. Unknown rights block public/commercial delivery.
7. Design voice, music and SFX as separate buses using `references/sound-studio.md`. Measure the final rendered master; never claim target compliance without measurements.
8. Inspect the actual draft render using `references/semantic-qa.md`. Pixel difference is not semantic proof. Record critic scores and frame/time evidence in a report, then run:
```bash
python S/scripts/critic_check.py critic-report.json
```
The critic report must identify the actual render and timestamp/frame evidence. Average ≥8 and no category below 7 is a release target, not an assumed result. Maximum two repair rounds; after that stop and disclose.

V3 tooling validates project contracts and QA declarations. It does not itself generate a finished film, understand semantics from keywords, or run a critic without an actual render and evidence. Do not mark a QA gate PASS unless that check was performed.

## V4 design-to-motion compiler overlay (takes precedence for new productions)

V4 turns the visual plan into a structured design and object-level animation contract. The Director still owns meaning, concept selection, final scene code and QA decisions; validators do not understand natural language or judge beauty.

Before scene code:
1. Read `references/visual-compilation.md`, `references/motion-choreography.md` and `references/reference-lab.md`.
2. For supplied reference videos, run `python S/scripts/reference_lab.py ref.mp4 -o study/<name> --sample-fps 10 --flow-every 3`. For short hero passages, sample source FPS with `--max-frames`; use `--no-flow` for dense samples on slower machines. Keep source footage and extracted frames private. Flow and scene-change outputs are review signals, never verified camera/object identities.
3. Break the script into semantic beats by meaning, actions, entities, contrast and emotional intent. Do not equate one sentence with one shot. Preserve supplied wording and use actual voice timing when available.
4. Explore several genuinely different visual concepts for important beats. Read `references/creative-patterns.json` and shortlist at least three mechanisms from two or more families for each key beat. Adapt the chosen idea to this film's Visual Bible; the catalog is a source of concepts, not a set of fixed templates or prebuilt components. Record `creative_pattern_id` and `creative_pattern_reason` in the scene object, or use `custom` when a better original idea exists. Select for meaning, clarity, originality, continuity and feasibility; record why rejected alternatives are weaker. Never default to a template, card, icon or literal text label when a designed object or visual mechanism explains the idea better.
5. Create `visual-plan.json` using `schemas/visual-plan.schema.json` and `examples/visual-plan.example.json`. Design each scene before animating it: focal hierarchy, silhouette, construction/geometry, materials, surface details, lighting response, depth, negative space and camera intent. Describe the object itself, not merely what it represents.
5a. Add a concrete `design.render` descriptor to every visible object using `references/visual-rendering.md`. Choose the closest supported construction (`paper-sheet`, `glass-panel`, `metallic-orb`, `route-line`, `editorial-type`, `device-frame`, `data-bars`, `process-node` or `image-cutout`); do not treat prose-only geometry notes as a renderable asset. The descriptor must agree with the designed silhouette, material and role.
6. Give every meaningful object an initial state and separate property tracks. Specify position, rotation, scale, opacity, focus/material/shadow channels as needed. Choreograph meaningful actions with anticipation, primary action, follow-through, secondary motion, settle, hold and/or exit; do not force every phase into every move.
7. Specify camera tracks independently from object tracks. Screen-space text/UI and world-space objects must remain in their intended coordinate systems. Plan transition continuity across both sides of a seam.
8. Map sound events to visual actions. A sound effect needs a physical, UI or emotional reason; do not add a generic whoosh to every entrance.
9. Validate and compile before implementation:

```bash
python S/scripts/visual_compile.py visual-plan.json --validate
python S/scripts/visual_compile.py visual-plan.json --compile -o motion-timeline.json
```

Use `assets/kit/visual-plan-player.ts` to evaluate the compiled timeline at each Remotion frame. It resolves active scenes, object property state, independent camera tracks and frame-aligned sound events. Then use `assets/kit/visual-plan-renderer.tsx` to render the evaluated objects; call `assertRenderableVisualPlan()` before rendering so missing/unknown construction recipes fail early. Use `assets/kit/motion-spec.ts` for typed scalar/vector/colour tracks and cubic Bezier path primitives. The compiler currently validates semantic coverage and structured design/motion data; it does not generate arbitrary meshes, understand the script, or prove the rendered image is correct. Inspect the actual design frames, full-speed motion and sound after rendering. If a track type is unsupported, extend the typed contract and add a fixture before claiming it works.

Keep the rendering ladder: Remotion 2D for typography/UI/data, 2.5D for spatial worlds, and true 3D only behind a pinned package matrix and actual render fixture. Do not add or upgrade `@remotion/three` or other renderer dependencies blindly. V4 build status, remaining gates and implementation roadmap: `docs/V4_MASTER_BUILD.md`; run the real-world acceptance suite in `docs/V4_USER_TEST_PROTOCOL.md` before claiming production readiness. The earlier design rationale remains in `docs/V4_AUTONOMOUS_MOTION_DESIGN.md`.

## Token discipline
- Read a reference file only at the step that names it. Scripts do the mechanical work; don't hand-write it.
- One `src/Film.tsx` world built from the kit (`assets/kit/mg.tsx`). Look at ONE contact sheet per QA pass.
- Don't re-read files you just wrote. Never deliver a render the user didn't ask for: open Studio; a small QA
  preview render for `mix_check.py` is fine.

## The loop (S = this skill's folder)

| # | Step | Do | Gate |
|---|---|---|---|
| 0 | **Direct** | Read the whole input. `references/modes.md` → `Mode` + `Arc` (mood turns). Reference videos given or a profile exists → `references/style-profile.md`. | mode, arc, profile written in the plan header |
| 1 | **Script** (A) | Topic → `references/script.md` (script master: research with 2 sources, hook patterns, spoken rhythm, the read-aloud pass). Script given → keep the words, one sentence per line in `script.txt`. | `python S/scripts/script_check.py script.txt` PASS (topic) / notes reported (given script) |
| 2 | **Timing** | Real voice → `vo.wav` + `words.json` (`{words:[{text,start,end}], lines:[…]}`), `python S/scripts/voice_check.py vo.wav` + `python S/scripts/sync_check.py vo script.txt words.json` (the voice said every script word). No TTS yet → `python S/scripts/est_timing.py script.txt -o words.json` (placeholder). | voice_check 0 issues |
| 3 | **Storyboard** (B) | `python S/scripts/sync_check.py words words.json > wordmap.md` lists content words (names, numbers, action verbs, places) with their time. Use them to anchor meaningful visual events (`on 'word' → what changes`); several words may share one continuous shot, and a cue word does not automatically require a cut. Read `references/visual-devices.md` + `references/plan-format.md` + `references/moves.md` (30 ready, aspect-aware heavy moves: 3D camera tours, crash zoom, particles, data, kinetic type; prefer one when its meaning fits; promos and music-led films can be a chain of moves, but a voice-led documentary stays ONE world with a travelling camera and uses moves as sub-beats inside it: measured, the chain moved less) + `references/taste.md` (anti-AI look, Never ship, the default mind) + `references/art-direction.md` (V6: pick the `Theme` from `themes.json` and change one thing, the `Background` kind, the `Captions` style and place, the real `Assets`: every brand the voice says as its real logo via `logo.py`; a process the voice describes becomes a `Flow`/`Loop`/`Stack` diagram). First the **idea**: write three of different kinds, keep one (`Idea: … — rejected: A; B`), name the screenshot-worthy `Hero moment` and the film `System` (clock · blur grammar · accent meaning). Then write `plan.md` with a `Brief` as beat-led shots, each with a `Weight` 1/2/3 (≤ a quarter are 3: emphasis is spent, not spread) (`### B3 · L2 · "…"`, `### B4 · L3-4 · "…"`): split a line with two ideas, hold one picture over lines that share it, vary shot size, name holds. | `python S/scripts/plan_check.py plan.md script.txt` = PASS + `python S/scripts/sync_check.py plan plan.md words.json` PASS; when using structured `visual-plan.json`, `python S/scripts/pattern_catalog.py --check --plan visual-plan.json --require-patterns` PASS |
| 4 | **Self-verify** | Score every shot on the 5 tests below; any ✗ → redesign that shot, not the plan. | all ✓ |
| 5 | **Media** | Real logos first: `python S/scripts/logo.py <dir> <slugs>` (Simple Icons, unaltered marks + brand colour + credits). Real, legal assets only; B-roll/photos/SFX/music via `python S/scripts/media.py search|get|add` (`references/media.md`). Otherwise build the object in code. No emoji, fake UI or invented numbers. **Premium heroes/characters:** write the 2-3 image prompts of the Look Lock (A hero sheet, B grounds + parts, C style frame; `references/ai-asset-sheets.md`), give them to the user, cut the sheet with `python S/scripts/split_sheet.py`; add a `Map:` line per shot (visual kind → motion → review, `references/motion-map.md`). | `python S/scripts/media.py check` = PASS |
| 6 | **Build** | `python S/scripts/new_project.py <dir> --words words.json [--audio vo.wav] [--size 1080x1920]` (music-led: `--music m.mp3 --beats beats.json`, see `modes.md`); build the **Hero moment first** and look at its still before the rest; write `src/Film.tsx` from kit + `src/moves/*` with the measured eases `M.*` (landing `M.softLand`, hero `M.snapSettle`, leaving `M.accelExit`; camera `snapZoom`/`dive`/`pushFor`); timing only from `L[i]`, `LE[i]`, `wf('word', n)`, `beatF(n)`. `src/Main.tsx` keeps a slow ambient camera drift on the whole film (holds never go dead); switch it off only for pixel-still UI demos. V6 look kit: `theme.ts` (`themed()`), `bg.tsx` `<Backdrop>`, `captions.tsx` `<Captions>`, `brand.tsx` `<LogoBadge>`/`<Slab>`, `diagram.tsx` `<Flow>`/`<Loop>`/`<Stack>`; move visible objects with `stage3d` `track()` (from rest = in-out, never an ease-out jump); V11 one-take kit: `continuity.tsx` `SharedElement`/`focusKey`/`Orbit`/`Ripple` + `kinetic.tsx` `TypeOn` (`references/continuity.md`: each hero is born from the previous shot's object). Numbers: `references/premium.md`. | `npx tsc --noEmit` + `film_lint.py <dir>` + `sync_check.py code plan.md <dir>` PASS |
| 7 | **Sound** | `references/sound.md`: preserve voice, use `VoiceAwareMusic` for a word-aware music bed, and map 4–10 meaningful SFX to visual events with `VisualPlanSoundEvents` (`src`, frame, intent, volume and duration). | volumes in range |
| 8 | **Verify** | Pictures: `node qa-stills.mjs` → `python S/scripts/sheet.py <dir>` → check `out/sheet.jpg` against the plan → fix. Sound: `npx remotion render src/index.ts Main out/preview.mp4 --scale 0.5 --crf 28` → `python S/scripts/mix_check.py out/preview.mp4 --words public/audio/words.json` → `python S/scripts/motion_check.py out/preview.mp4 --expect <s>` (gates G0 render exists, G2 no flat run > 3 f, G3 end hold ≤ 1.4 s; motion median ≥ 0.2, no dead air > 2 s) → `python S/scripts/sync_check.py render plan.md words.json out/preview.mp4` (meaningful beat events align to visible changes within ±3 f; do not force a cut for every content word) → `python S/scripts/smooth_check.py out/preview.mp4` (no 1-frame jumps or freezes: the "cards get stuck" look) → promos/UI films: `python S/scripts/rhythm_check.py out/preview.mp4 --profile ui-promo` (still ≤ 35 %, hold ≤ 0.7 s, no cold cut) + `fill_check.py out/preview.mp4 --profile ui-promo` (focal fill median ≥ 0.6, ≤ 20 % small frames: no small card on a void) → reference given: `python S/scripts/bar_check.py ref.mp4 out/preview.mp4` and look at its board → style frame (Look Lock C) given: `python S/scripts/style_match.py style.png out/stills/*.png --board out/style_board.jpg` PASS. Describe every sheet frame in one sentence before judging. Fast moves hide problems BETWEEN stills: for each Weight-3 shot render its range small and tile it (`npx remotion render src/index.ts Main out/r.mp4 --frames=<a>-<b> --scale 0.25` → `ffmpeg -i out/r.mp4 -vf fps=8,scale=320:-1,tile=6x4 out/strip.jpg`) and check overlaps, pops and the handoff. Then the creative critic + polish pass (`references/critic.md`). The critic must score the exact MP4 using the `render_sha256` in `qa-report.json`, with frame/timestamp evidence for all 10 categories. Finish with `python S/scripts/release_gate.py --video out/final.mp4 --project project.json --beats beats.json --script script.txt --words words.json --sound-plan motion-timeline.json --critic critic-report.json --project-root .` (promos: `--profile ui-promo`); it reports technical and creative verdicts separately; missing gates stay NOT_RUN and the project is not release-ready. | checklist below all ✓ |
| 9 | **Deliver** | Open Remotion Studio (`npx remotion studio`), give the link, what to check, `NOTE.md` (honest report with the printed numbers, `critic.md`); when the user reacts, append one line per reaction to that `taste/verdicts.md` (format in `taste/verdicts.md`) and `python S/scripts/media.py credits` for the description. The user renders. | Studio plays |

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
| on-screen text repeating the voice | 1–5 spoken words, one keyword restyled; the picture carries the rest |
| stock motion-graphics clip-art: film-strip cards, play triangles, image-placeholder icons, coins/$, gears, keys for "API", lightning, particle/confetti bursts | the real thing from the story (a frame, a photo, the product's own UI) or the film's own material |
| every word blurs or rises in, everything starts together, the same 0.08 s stagger | words cut on; a lead and uneven reactions; durations from distance (`durFor`) |
| stock clip that shows the topic, not the beat | an action query, a better clip, or build it in code |
| motion on everything, mood change every line | holds; mood turns only at the Arc's turns |
| guessed times, uninstalled fonts, unverified facts, unclear licences | `words.json`, kit/loaded fonts, 2 sources, `media.py check` |
| the "AI look": blue-cyan / purple-pink gradients, glow on everything, colourful smoke | grounded palette, quiet ground, glow only on light sources (`taste.md`) |
| flat slides: small centred text on an empty frame (motion median < 0.2) | a library move: camera travel in 3D, crash zoom, particles, data that draws itself |
| a flat or default background; random colours; one default font everywhere | a theme (60-30-10, contrast-checked), a designed `Backdrop` with light behind the subject, a display + text font pair (`art-direction.md`) |
| a generic caption band at the top of the frame | `Captions` low-centre in the theme style, ≤ 3 words, the spoken word marked; hidden when kinetic type carries it |
| a brand or app named but not shown, or drawn as a generic icon | its real mark: `logo.py` → `LogoBadge` (unaltered, brand colour, badge with depth) |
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
- [ ] `motion_check.py` PASS (G0/G2/G3 + motion); greyscale middle frame still reads (`taste.md`)
- [ ] theme passes `theme_check.py`; ground is a `Backdrop`, not flat; captions not on top; every named brand shows its real mark; `smooth_check.py` PASS
- [ ] `media.py check` PASS; critic's top 3 fixed + polish pass; `npx tsc --noEmit` passes; Studio plays

## When the agent can't do something
| Missing | Do instead |
|---|---|
| image input | build the sheet anyway; tell the user the visual review was skipped and what to look at in Studio |
| subagents | run the critic prompt yourself after the sheet, before re-reading the plan |
| network / API key | local or user files (`media.py add`), or build the picture in code; say which shots changed |
| TTS / voice | `est_timing.py`; tell the user the timing is a placeholder |
| Chrome for Remotion | `npx remotion browser ensure`; if that fails, report the exact error, don't fake QA |

## Files
- `references/`: `continuity.md` (V11 one-take handoffs), `production-orchestration.md` (role hand-offs, stage ledger and approval gates), `creative-patterns.json` (50 semantic design blueprints; validated by `scripts/pattern_catalog.py`), `art-direction.md` (V6: theme, type, ground, captions, logos, diagrams, reference bar, smoothness), `moves.md` (generated move catalog), `taste.md` (anti-AI look), `modes.md` (mode + mood routing, music-led), `script.md`, `plan-format.md` (V2 shots + V1), `visual-devices.md`
  (meaning → device; footage devices), `premium.md`, `sound.md`, `media.md` (B-roll, SFX, music, rights),
  `ai-asset-sheets.md` (Look Lock: 2-3 AI images = heroes, grounds, style frame; prompts, resolution gate), `motion-map.md` (visual kind → motion recipe → review), `style-profile.md` (learn a look from references), `critic.md`, `creator-raw-motion-edit.md` (raw footage, before/after).
- `assets/kit/mg.tsx` (EASE, measured eases `M` + `MF` frames, `twos`, `snapZoom`, `dive`, `pushFor`, `Smear`, ramp, keys, camAt, Camera, Parallax, material, Shadow, LightSweep, BlurWords, InlineSlot,
  morphBox, Counter, Ring, Field, Grain, Vignette, musicBed), `look.ts` (LOOKS, useLayout: 9:16/16:9 safe zones + type scale),
  `fx.tsx` (ShaderField, Swarm particles, DrawPath, morphPath, InkReveal, FastBlur, fitFont), `stage3d.tsx` (3D camera = pose⁻¹),
  `kinetic.tsx` (Kinetic, WordSwap), V6: `themes.json` + `theme.ts` (14 looks), `bg.tsx` (Backdrop ×6, Reveal, Dither), `captions.tsx` (7 styles), `brand.tsx` (LogoBadge, ImgBadge, Slab), `diagram.tsx` (Flow, Loop, Stack), `stage3d.tsx` `track()`, `moves/` (30 moves), `before-after.tsx`, `fonts.ts` (`useFonts()`), `assets/fonts/`, `assets/template/`.
- `gallery/lab`: every move as `<id>-v` / `<id>-h`; `node gallery/lab/stills.mjs <ids> auto:4` → contact sheets. `gallery/index.html`: browse the moves.
- `scripts/`: `pipeline_state.py` (11-stage resumable ledger), `pattern_catalog.py` (creative blueprint validator), `new_project.py`, `est_timing.py`, `plan_check.py`, `sheet.py`, `voice_check.py`, `splice_line.py`,
  `media.py`, `mix_check.py`, `motion_check.py`, `film_lint.py`, `script_check.py`, `sync_check.py`, `beats.py`, `moves_catalog.py`, `ref_study.py`, `raw_review.py`, `cut_list.py`, V6: `theme_check.py`, `logo.py`, `smooth_check.py`, V11: `rhythm_check.py` (rhythm vs genre profile), `fill_check.py` (focal fill vs profile), `bar_check.py` (numpy + Pillow), `shot_find.py`, `split_sheet.py` + `prep_cut.py` (asset sheet → cut-outs), `style_match.py` (film vs style frame). Python 3.10+ and ffmpeg; extras:
  `sheet.py` Pillow; `voice_check`/`splice_line` numpy + soundfile; `ref_study` numpy + Pillow; `raw_review`
  faster-whisper + numpy (`uv run --with … python …` works without installing). Most have `--selfcheck`.
- Deeper study (optional): if the `motionmaxxing` skill is installed, its `references/motion.md`, `transitions.md`
  and `type.md` hold the full measured tables behind `premium.md`, and `python3 <motionmaxxing>/scripts/precedent.py
  query --beat proof --content ui --text "<what the shot shows>"` returns precedent rules for one shot. Its runtime is
  GSAP/HTML: borrow numbers and judgments, keep building in Remotion here.
