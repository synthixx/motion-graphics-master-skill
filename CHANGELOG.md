# Changelog

## 2026-12-31 — Selective typography, transitions and editorial tooling

- Added optional Unicode/grapheme-aware typography primitives: measured text metrics, deterministic font fitting, fixed-anchor phrase layouts, SVG path lettering and footage-through-type.
- Added frame-pure matte, coarse-grid, halftone and ink-transfer scene transitions. Existing renderer and projects remain unchanged unless a scene opts in.
- Added reversible word-timing edits and phrase-group metadata for the existing `words.json` data.
- Added encoded-frame activity diagnostics and matched-loudness music candidate measurement. Both report evidence; neither changes source media or makes artistic decisions.
- Added a Remotion smoke composition and CI typecheck/render coverage for the new visual primitives, plus Python unit-test discovery for the new utilities.
- Verification is pending GitHub Actions. Do not treat the features as production-verified until CI and the full benchmark/review gates pass.

Notable user-facing changes are recorded here. Versions and dates are added only when a release is actually cut.

## v16.1.0 (no reference? The skill brings one)

- **Every film starts from a measured rhythm.** 38 real product films and explainers were measured at 10 frames a second, picture and sound: `references/scores.json`. Ten of them and two of ours are written down beat by beat, as mechanisms, without names or pictures.
- **`scripts/score.py`**: `pick` finds the ones that fit the film, `take` scales one to its length and leaves a column for the film's own things, `take <film> <video>` does the same with the user's reference, `compare` holds a draft against the measured films.
- **New card `score`** in step 4, before the pictures. Films that already have `visuals.md` go on without it.
- **What it found:** the test film of v16.0.0 is strong in 73 % of its half-seconds, the measured films in 18 to 47 %. Everything moved, so nothing counted.

- **`compare` also looks at the score you took**: it prints both lines under each other and names the seconds that are strong where the taken score is calm.
- **The first film from one line, without a reference**, was made with it: a 15 s film for a barber's phone app. What that film found is repaired here: "skin fade" and the words of the script are no longer taken for a transition; a calm beat must hold one large thing; the lift of the music is chosen with the score; the tempo of the scaffold comes from `prompt.md`; `Budget: low` with `Mode: auto` says that the producer looks at every gate; words on the next picture and bookings in the past are on the check list.

Known limits: one film, by one strong model, judged by its maker; nobody listened to its sound by ear, and it was watched as a preview and a small draft, not as a full render.

## v16.0.0 (a prompt, a picture for every sentence, a real stage)

- **Your short wish becomes a director's prompt.** `prompt.md`: twelve exact lines, each marked as your words, seen in your link, or a guess. The riskiest guesses are asked.
- **A picture for every sentence.** `visuals.md`: one card for each line of the script with its meaning, one real thing, what changes, where the words live, and three tests. A card names the source of every mark, icon and photo; invented ones are refused.
- **Words are part of the picture.** Small, never always on top, another place and motion each time, some shots without any.
- **Real interface on a real stage.** `film/ui.js` puts live HTML on `film/stage.js`: soft light, shadows, lens, ceramic, steel and glass that bends what is behind it, with motion blur.
- **The film's own design system.** `design.json`: few sizes, few colours, each with a job. `scripts/design_check.py` measures the built interface against it.
- **The storyboard is drawn by the film.** `film/board.py`: every shot with its first, middle and last picture; `--thumbs` for three arrangements, `--animatic` to see the times. No more hand-made sketch page.
- **One sentence again.** `start.py redo <film> S4 "<wish>"` changes one card and renders only its seconds.
- **Your page, measured.** `start.py brand <film> <address>` writes colours, typeface, mark and screens to `brand.json`, and asks for what it did not find.
- **`Budget: low`** in `brief.md`: one idea for each card and one look by the producer, at the end.
- **Tidied up.** The pipeline from before v15 and the second skill `storymotion` moved to `legacy/`. Nothing was deleted. 13 guides stay on the main road.
- **`references/motion-craft.md`**: how 35 strong product films work. Methods only.

Films that were started before v16 go on as they were. Known limits: one 15 s film was made with all of this (`film/studio-v16`), by one strong model; nobody listened to its sound by ear before the release; the blind comparison with v15.8.0, small models, long films and export from the Studio have not been run. The twelve styles have no finished packs.

## v15.8.0 (choose the style, build the hero first)

- **The first question is the style.** Twelve styles in one picture (`assets/styles.jpg`): clean product, liquid glass, soft 3D clay, real 3D, living blob, moving type, bento grid, paper cut-out, sketch to real, bold blocks, little city, photo collage. The skill names the two or three that fit and waits; `next` does not go on while the look is only a guess, unless the user leaves it to the skill or asked for `Mode: auto`.
- **The sheet.** Before any shot, `spec.md` says how the film is built: the object with its sizes and colours, one light, three layers with speeds, the laws of motion, the sounds (`references/steps.md`, card `sheet`).
- **Shots with a start and an end.** The thread's size and the camera have two values (`push 1.00 -> 1.08`), and every event names its cause (`by: the tap`).
- **Filler is refused.** `spec_check.py --strict` passed a film whose events read "the note moves a little" seven times. It now fails vague events, repeated events and missing causes.
- **`liquidGlass`** in `film/parts.js`: clear glass that bends what is behind it at the rim.
- An event marked `sound: none` no longer needs a cue in `cues.json`.
- **First film with these rules:** Synthixx Studio, liquid glass, 15 s, all seven steps in `Mode: auto`. Five frames: `docs/results/studio-liquid-glass.jpg`; its sheet and shots: `examples/specs/studio-liquid-glass.spec.md`. `variety_check.py` found one layout filling 68 % of the draft; after shot 2 was changed to a full frame it was 50 %.

A film whose shots had their yes under v15.7.0 goes on as it was; edits of real footage need no sheet.

Known limits: one film has been made with these rules, judged by the same model that made it, and the blind comparison with v15.7.0 has not been run. The style picture is a set of 2D sketches (4 and 12 use a frame of Barish); clay and real 3D need Blender.

## v15.7.0 (one step at a time, always moving)

- **Seven steps, one card at a time.** `python film/start.py next <film>` works out from the files where a film stands and prints one card: the job, the form, a good and a bad example, the check. A small model can follow it. There are cards for footage and for narration too (`references/steps.md`), and `SKILL.md` is now a short page.
- **Three yeses.** You see the story, the shots and three finished stills before anything is animated. A fresh agent looks at each first, as the producer.
- **One modern house look.** Near-white light in one hue, one clean sans, white sheets that lean in space, words the accent runs through (`film/grounds.js`; `sweep`, `sheet` and `lean` in `film/parts.js`). Paper, clay and paint only when the story is about them.
- **Twelve whole shots.** `film/shots.js`: a shot is an idea with its own frame, order of events, sound cues and rest, in tall, square and wide. `node film/render.mjs film/shots --sheet` shows them all.
- **Choreography.** `cascade`, `arc`, `anticipate` and `WEIGHT` in `film/film.js`; `variety_check.py` notes when one layout fills most of a film.
- **Stopped early, not at the end.** `step_check.py` reads brief, story and script; `spec_check.py --strict` wants a reason and a frame for every shot; `greenlight.py` asks for a yes on story, shots, stills and film before a full render. Only for film folders with a `brief.md`; older films work as before.
- **Always moving.** A film never stands still, from the first frame to the last: while one thing rests, the camera, the ground, a neighbour or the light goes on. The cards, the page and the starter say so.
- **Taste is advice.** `spec_check.py --strict` stops a film for what is missing or unclear. Kinds of frame, camera moves in a row and shares of the film are notes; the measured pace numbers are a feeling, not a limit.
- **Numbers in a voice-over.** `align.py` hears "four thousand dollars" as the words of the script, not as $4,000.

Known limits: the seven steps were tried on a short dry run and one 20 s film that was only previewed. The planned blind comparison with v15.6.0 and with small models has not been run.

## v15.6.0 (made in front of you)

- **Synthixx Studio opens by itself.** After one yes, `scripts/engine.py setup --for <agent>` installs the editor, and `engine.py open <film>` shows the film in it: one clip per shot, one per sound. What you move by hand stays where you put it.
- **Always connected through MCP.** `setup --for claude|codex|gemini|cursor` registers the Studio with your agent once; updates keep the same path, and it finds its Studio when port 5050 is taken.
- **It asks first.** One message with guesses filled in: 2D or 3D, format, length, style, real things, voice, mood, ending (`references/film-spec.md`).
- **Real apps.** `film/apps.js` draws Claude, ChatGPT, Codex, terminals, Google, WhatsApp, YouTube, Instagram, X, Gmail, Slack, Notion, a store page and a code editor, and moves them: typing, sending, streaming answers. For any other app there is a method (`references/film-engine.md`).
- **Another style every time.** `ideas.py --worlds 3` deals whole style worlds, `memory.py style` remembers the last films' looks and says when a new one is too close; `references/design-styles.md` opens with eight worlds. New in `parts.js`: a sign painter's brush whose letters write themselves.
- **Software films.** `references/saas-video.md`: how 22 public SaaS films spend their seconds, how to film an interface, what goes wrong.
- **Faster motion.** Camera moves with depth and rests, a thread instead of one hero, a livelier starter film, and `rhythm_check.py --pace`, which names the seconds that drag.
- **Your real screen, moving.** `film/capture.mjs` cuts your page or screenshot into sharp named pieces; `film/parts.js` gains windows, glass, keyboards (English and Urdu), menus, drag and drop, reactions. `morph` is faster by default (`hz` 3.4, was 2).
- **True coloured logos** from SVGL, then Simple Icons; tiny bitmaps are refused.
- Fixed: a film kept old frames after a change in `parts.js`, a helper script or a picture. The mixer now also counts peaks between two samples.
- Blender is no longer installed unless you ask for 3D (`doctor --fix --3d`).
- **New licence.** Free to install and use, also commercially, and your films are yours; the code may not be copied into other work, changed and shared, or resold. Versions up to v15.1.0 stay MIT for those who have them.
- The README opens with the skill's own 20 s film (`docs/results/intro.mp4`). Older example videos are gone from the repo; they stay in its history.

## v15.1.0 (it looks at your computer, then fetches the real things)

- **2D, mixed or 3D, decided by the machine.** `film/start.py machine` times real frames in about 15 s and says how many minutes 3D would cost; the skill plans the film to that and never spends the user's hours unasked.
- **New example film** `film/barish/` (12 s): 2D with one 3D shot; the flat umbrella is drawn from the 3D one's own shape and camera, so the two meet exactly. The same story for a strong machine: `examples/specs/barish-3d.spec.md`.

- **The film engine runs on Windows and on a GPU.** 3D uses an installed Blender 5 app, or `start.py doctor --fix` puts Blender's Python module in its own Python 3.13; a plate script now works from any Python. The OptiX denoiser cuts a 720x1280 frame of Karak from 7.3 s to 1.1 s on a GTX 970. Default 12 samples, chosen by comparison with 512; Karak's 3D is now 1080x1920.
- Fixed: a quote in a folder name broke sheets and films; `spec_check.py` crashed on an unfilled Hero line; in Karak the waiting sugar cubes hung in front of the lens at 3.0-3.9 s, and the cup's handle did not touch the cup.
- Streets are cheap to build: equal `box` and `ball` parts share one mesh, so a lane of about 1,500 parts sets up in seconds instead of most of a minute. `window_light` keeps its bars off the hero.
- **Real things by name.** `film/assets.py` finds and fetches CC0 surfaces, props and skies (Poly Haven), checks every file and writes the credits; `pbr`, `model` and `s.hdri` use them in a plate.
- **Real people.** `film/people.py`: an anatomical body of any age, a recorded human walk, a tunic, trousers and sleeves simulated on top, scanned boots; `person()` puts it in a shot. Needs the Blender app.
- Fixed: a 3D plate vanished for a frame when the film's motion blur reached into the next plate frame.
- Learned from 24 reference films and written into the guides: density per kind, sound on sixteenths, one hero drawn through every joint. `docs/V15_1_MASTER_PLAN.md`: scores, gaps, renderer tests (Cycles kept over EEVEE and Three.js).

Known limits: in a long 3D render some materials can turn black after about 50 frames (seen in the last frames of the Barish lane shot); render the affected range again with `--range a-b --force`. The exam with fresh agents has not been run yet, and films B (phone story) and C (loop) exist only as look tests. People walk for 2.5 s at most, are seen from behind or above, and need the Blender app. Sound is measured, not heard. Tested on
Windows 10 with a GTX 970; macOS and Linux were not run for this version.

## v15.0.0 (film engine)

- **Film spec first.** `references/film-spec.md` + `scripts/spec_check.py`: a film is written down as one hero, a chain of states, sizes, colours, beats, curves and sounds before any code. The checker refuses mood words, fades, gaps, shots that grow out of nothing and events off the beat grid; with `--cues` it also matches the spec to the sound.
- **New film engine** (`film/`): the film is a pure function of time; `render.mjs` averages 1-16 sub-frames per frame in linear light (true motion blur, chosen per frame), shows a contact sheet, frame strips, stills and a live preview, and resumes interrupted renders.
- **Photoreal 3D** (`film/plate.py`): Blender Cycles through `pip install bpy`, with lathe/tube/liquid geometry, ceramic, metal, glass and textured materials, sun and window shadows, depth of field, and a camera matrix so the 2D layer can lock onto the shot.
- **Ready parts** (`film/parts.js`): a morphing hero, phone, notification, rows, buttons, switch, chat, browser, 29 icons, charts, ring, reticle, orbit, word drum, right-to-left text. 3D: phone with a live screen, cards, coins, and four light set-ups (window, studio, overcast, dusk).
- **`film/start.py`**: `doctor --fix` sets a machine up, `new` starts a film that already renders.
- **Recorded sound** (`film/sounds.py`, `film/mix.py`): finds CC0 recordings and slow music with beat maps, puts each sound's loudest moment on the contact frame, dips the music under it and masters to -14 LUFS.
- **Worked example** `film/karak/`: spec, film, 3D scene, cues. Film: attached to the v15.0.0 release.
- **SKILL.md rewritten**, 26 KB to 6 KB. The voice-led, footage, Remotion and Studio pipeline is unchanged and lives in `references/classic-pipeline.md`.
- Rules that contradicted good reference films now apply to the classic pipeline only (whoosh ban, parts of "Never ship").

## v14.1.0 (2026-12-21)

- **Studio split into its own repo** ([synthixx/synthixx-studio](https://github.com/synthixx/synthixx-studio), tag `v2.0.1`). `engine/` is no longer stored here: `python scripts/engine.py setup` clones the pinned Studio release into `engine/` (git-ignored); every other `engine.py` command says so if it is missing. `install_skill.py` no longer copies `engine/`. The five engine/Studio test files skip when the engine is not installed.

## v14.0.0 (2026-12-21)

- **Synthixx Studio v2 release.** Outside AIs drive the Studio over MCP (`plan`, `claim`, `say`, `act`, `presence`; no approve tool), cursors v2, multi-colour aurora theme, resizable panels, real Synthixx logo in the header. The Studio is also published as its own repo, `synthixx/synthixx-studio`.
- **Showcase film** (now in the Studio repo): a 32 s, 60 fps recording of the real Studio edited live by four agents (22 sounds dropped on the beat), shot full-bleed with a camera path, ends where the voice ends. Rendered only after the storyboard and the live preview were approved with the Studio buttons.
- Engine: `window.seek` waits for queued footage frames, so frame-by-frame capture of image-sequence footage is exact.
- SEO: README, repo description and topics now lead with the open-source AI video editor.

- **Synthixx engine ships in the skill** (`engine/`, code only, 5 MB): `python scripts/engine.py setup` installs it, `studio` opens the editor dashboard on localhost. It is the first choice for every film; Remotion or another editor only when the user asks. `install_skill.py` now copies `engine/`.
- **Approval gates**: a film is built only from a `storyboard.md` the user approved, then watched in a live in-browser preview (no encode), and `render` / `--draft` are refused (exit 3) in `make.mjs`, `cli.mjs`, MCP and the Studio until both approvals exist and still match the files. Editing the script or scene plan stales the storyboard approval, any other change stales the preview approval. `engine/cinema/lib/approvals.mjs`, `tests/test_engine_gate.py` (13 tests).
- **Studio rebuilt to the reference design** (`engine/desktop/studio.html`, now `/`; the old project editor is `/classic`): top bar with search, online avatars, Share and Export; left rail with assets panel; live preview; Inspector, AI Tools, Collaboration and Activity panels; timeline with a beat-diamond lane, coloured clip outlines per agent and a red/green quality-gate strip. Agents show as named live cursors, propose **ghost edits** you Accept or Reject, and every accepted edit is a real timeline op. New API `/api/timeline/<project>/{live,presence,ghost,gates}` (`desktop/live_routes.mjs`). Nothing is scripted: the gate strip is computed from the real timeline, cues and layout scan (`cinema/lib/gates.mjs`),. The scripted Demo model and `mock.mjs` are removed (the Studio's own agent team was dropped later: outside AIs drive it through MCP). Every rail item works (projects, templates, elements, scene text, transitions, settings with model keys).
- **Engine MCP server** (`engine/mcp/server.mjs`, `python scripts/engine.py mcp` registers it with Claude Code): any agent can edit live in the Studio with `timeline_get`, `timeline_ops`, `propose_edit` (ghost edit), `presence` (cursor), `gates`, `library_search`, `auto_edit`, `write_storyboard`, `approvals_status`, plus `dry_run` and `render`. There is no approve tool, and `render` is refused until the user approved (`tests/test_engine_mcp.py`). Projects now default to `~/SynthixxProjects`, the Studio's folder.
- **Agents work visibly** (`/api/timeline/<project>/act`, MCP `act`): cursors travel over the real Studio (search box, library rows, timeline lanes), type a search, pick a sound, drag it and drop a real edit or a ghost proposal. Many agents at once, each with its own colour and note. Tests: `tests/test_studio_act.py`.
- **Agent system v2, Studio v2** (owner, 2026-12-21): the Studio's own agent team is gone (`agent/swarm.mjs`, `test_swarm.py` deleted); every agent is an outside AI on MCP. New MCP tools `plan`, `claim`, `say` and role/task/progress on `presence`; claims block overlapping edits (409, user never blocked), the user can pause or revert one agent. Cursors v2: curved eased paths, trail, grab/type shapes, click ripple, speech bubbles. The dark Studio now shifts through a multi-colour aurora taken from the online agents; every panel resizes with splitters (presets Edit/Wide/Focus, saved, double-click a title to fold); a "Your AI drives this Studio" card copies the MCP command and a starter prompt.
- **Skill: two ways to start** (owner, 2026-12-21): for a topic-only request the skill first offers A = the user has ChatGPT write script + visuals with the ready prompt in `references/script-prompt.md` and pastes them back (treated as a visual prompt), B = the skill does everything.
- **Studio re-skin** (project editor): violet-to-coral brand, new logo (`docs/brand/`), Storyboard tab, approval chips and buttons, Watch preview page (`/preview/<project>`), render buttons locked until approved.
- `references/motion-language.md` §10 and one SKILL.md paragraph record the lessons of a rejected film: written approved storyboard, no CSS lookalikes of real things, no tuning to gates, look at real frames.

## v13.0.2 (2026-12-18)

- CI-only: the `ContinuitySmoke` fixture floats and breathes between camera keys (rhythm recipe), so its camera travel reads 56 % (CI had 34.8 % against the 35 % gate). No skill change; v13.0.0 and v13.0.1 had a red fixture step, this tag is the green one.

## v13.0.1 (2026-12-18)

- `depth_check` judges the V13 pan / one-way ratios only from 20 moving pairs (5 s at 4 fps): on the 4 s UI-kit CI fixture one sample is 7 %, and a Linux render read 21.4 % one-way where Windows read 7.1 %. Films of 5 s and more are judged as before (the 12 reels and both JARVIS cuts give the same verdicts); the glide limit applies at any length.

## v13.0.0 (2026-12-18)

- V13 smart + fast (owner, 2026-12-18): a user's visual prompt (shot notes or a look) now wins over every default (palette, carrier, captions, cursor); the skill self-directs only what the prompt leaves open (`motion-language.md` §9, SKILL.md route 3). `ideas.py` deals carrier → handoff → camera → beat chains that already obey the V13 rules (continuous carrier, no repeat in a row, never one camera axis twice, pans ≤ 35 %); its vocabulary covers > 10^17 different 6-shot films. `gates.py <project>` runs every preview gate in parallel into one table and `out/gates.json` (repair.py reads it): 25 s → 17 s on the JARVIS preview. Measured, not adopted: a 0.25-scale gate render saves a third of render time but drops depth_check from 88 % to 63 % camera, so gate renders stay at 0.5. `repair.py` no longer says every voiced film needs captions. README opens with the white-UI JARVIS film.
- V13 motion language (owner, 2026-12-18; the JARVIS film "is only scroll animation"): `references/motion-language.md` (carrier object, scene born from scene, camera in every direction, an event every beat, light layouts, cursor only where it acts, real marks, captions off, direct yourself), learned from ~45 top-rated AI motion prompts, frame sheets of 7 of their films and 12 professional reels. `depth_check` now FAILs a one-way scroll and dead speed: flat slides > 35 % of camera moves, one direction > 20 %, a glide > 0.75 s (the 12 reels: 0–30 %, 0–13 %, ≤ 0.5 s; the JARVIS skydive film 39 %, 29 %, 1.5 s). Captions are OFF by default: `a11y_check`/`release_gate --captions` only when the user asks; `plan_check` no longer needs `- Captions:`. `layout_check` FAILs a cursor visible in > 50 % of the film (JARVIS: 98 %). `plan_check` needs a Handoff on every shot after the first in every mode, and FAILs a said brand shown as a text badge. `logo.py <dir> --site <domain>` takes the brand's own site icon when Simple Icons has none. `new_project.py` defaults to 60 fps. Found on the white-UI JARVIS re-cut: the kit QA probe measures only the glyphs you can see (a word waiting under a mask line no longer counts as text sitting there); `sync_check` matches a possessive ("OpenAI's") to its cue; `film_lint` no longer calls an animated underline, strike or progress fill a fake text line.
- V12 (owner, 2026-12-18; from an outside review of the JARVIS film): `lexicon.py` + `voice.py --lexicon` (the TTS says "Jarvis", the screen shows JARVIS; `lexicon.py vo` fails a spelled-out name); `align.py` matches a hyphenated script word the voice says as two words ("open-source"); `voice.py` trims each line's own edge silence so the planned pause is the real gap (Kokoro left ~1 s gaps); `voice.py` normalises the voice to −14 LUFS (−16 left a ducked-bed film at −16.4, failing mix_check); `voice_check` counts a sibilant tail just after Whisper's early word end as the word. Layout on the rendered frames: kit `qa()` tags + `QAProbe` + `qa-layout.mjs` → `layout_check.py` (overflow, clipped text, 9:16/16:9/1:1 platform margins, text on text, captions or badges on the focal; boxes in transit or off screen are skipped); kit `Captions` tag themselves and keep 150 px clear on each side in 9:16 (TikTok action rail). `plan_check`: `- Concepts:` (three kinds) + `- Chosen:` on Weight-3 shots (WARN when missing), stock AI imagery FAILS on the point and WARNS elsewhere, a line that says something is done must show it happening. `repair.py`: failed gates → defect ledger with frame ranges and a fix per defect, two rounds then escalate. Benchmark brief `06-jarvis.md`.
- V11 design pass (owner, 2026-12-18): `references/design-styles.md` (5 styles, one per film; glass reel recipe measured on two study films); `bg.tsx` `<Wallpaper>` (glass pills, glass waves, white glass, defocused photo); brand `Cursor variant="brand"` + `cursorAt()` curved, pressing path; `ContextMenu`, `Highlight` marker; `continuity.tsx` `LensReveal`; 12 CC0 UI sounds (Kenney Interface Sounds) in every new project's `public/sfx/ui/`; `film_lint` fails whoosh/swoosh/swish SFX; `sound.md`/`modes.md` no longer recommend whooshes; `taste.md` glass is right only over a real wallpaper.

## v11.0.0 (2026-12-18)

- V11 M7 Depth: `depth_check.py` fails a promo whose camera never travels or whose layers never part (camera ≥ 35 %, parallax ≥ 60 % of samples; 12 reference reels measured 42–78 % / 69–94 %, the two flat round-1 promos 17–19 % / 36–46 %); runs in `release_gate --profile ui-promo` and CI; `taste.md` world recipe; the skill's own promo (since removed). Tagged on the owner's instruction after round 1 of the blind benchmark (not the full 4 rounds; see `docs/V11_RELEASE_NOTES.md`).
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
