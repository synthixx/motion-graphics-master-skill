<div align="center">

# motion-graphics-master

**An AI video agent skill for Claude Code, Codex, Gemini CLI and Cursor: AI motion graphics, Remotion explainers, Shorts, Reels and TikTok videos from a script. It turns a topic, script, voice-over or raw footage into a
finished, non-generic video in Remotion.** A beat-led storyboard with a verified visual for every shot, legal B-roll
with tracked rights, a checked sound mix. No editing or motion-design knowledge needed.

[![License: MIT](https://img.shields.io/badge/License-MIT-red.svg)](LICENSE)
[![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Remotion 4](https://img.shields.io/badge/Remotion-4-0B84F3)](https://www.remotion.dev)
[![Formats](https://img.shields.io/badge/9%3A16%20%C2%B7%2016%3A9-Shorts%20%C2%B7%20Reels%20%C2%B7%20TikTok%20%C2%B7%20YouTube-222)](#what-you-get)
[![Stars](https://img.shields.io/github/stars/synthixx/motion-graphics-master-skill?style=social)](https://github.com/synthixx/motion-graphics-master-skill/stargazers)
[![Motion Graphics Master Skill on AI Agents Listing](https://aiagentslisting.com/motion-graphics-master-skill/badge.svg?claim=e03b0cbfff7efc57505d482fd08dbba1)](https://aiagentslisting.com/mcp/motion-graphics-master-skill)
[![Motion Graphics Master score on AI Agents Listing](https://aiagentslisting.com/motion-graphics-master-skill/badge.svg?variant=score)](https://aiagentslisting.com/mcp/motion-graphics-master-skill)

![One script in. One coherent world, story-led shots, and a designed visual for every meaningful beat.](docs/results/hero.jpg)

</div>

## V11: the promo this skill made for itself

[![Motion Graphics Master V11 promo: a 3D camera travels over a designer's cutting mat from brief to storyboard, code, beat-cut timeline and QA gates](docs/results/promo-v11.jpg)](docs/results/promo-v11.mp4)

30 s, 16:9, music + sound effects. One 3D world (a lit cutting mat), one camera that never stops travelling, every cut on
the beat. The numbers on the gate card are this film's own measurements. Click the poster to play.
Music: "Super Power Pop Rock" by Kara Square, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)
([source](https://www.jamendo.com/track/1163228)); sound effects made in code.

**What V11 adds for AI motion graphics in Claude Code:**
- **Not flat, measured:** `depth_check.py` fails a promo whose camera never travels or whose layers never part
  (calibrated on 12 professional UI reels), and `taste.md` gives the world recipe: textured ground, light from one side,
  a travelling `Stage3D` camera, three planes.
- **Eyes:** `rhythm_check.py`, `fill_check.py`, `smooth_check.py` against a `ui-promo` genre profile.
- **Sound:** a beat grid and energy map from the music (`beats.py`), cuts on the beat, mix checked in LUFS.
- **Assets with rights:** every file in `media.json` with licence, route and reason.
- **Release gate:** accessibility (flash limit, captions), Urdu/RTL localisation, multi-format re-composition, and
  separate technical and creative verdicts.

Details: [V11 release notes](docs/V11_RELEASE_NOTES.md).

## Results: films made with these skills
Built from a plain script: one coherent visual world, shots cut by meaning, and a visual job for every important beat (9:16, ~28 s each).

| AI agent loop (motion-graphics-master) | Flamingo story (motion-graphics-master) |
|---|---|
| [![AI agent loop motion graphic video](docs/results/ai-agent-loop.jpg)](docs/results/ai-agent-loop.mp4) | [![Flamingo story motion graphic video](docs/results/flamingo-v5.jpg)](docs/results/flamingo-v5.mp4) |

### storymotion reels (Alight-Motion style voice reels)
One phrase per card: setup words, one huge key word, a cut-out hero, calm dissolves.

| AI insaan | Attention | Learning recreation (silent) |
|---|---|---|
| [![storymotion AI insaan reel](docs/results/storymotion-ai-insaan.jpg)](docs/results/storymotion-ai-insaan.mp4) | [![storymotion attention reel](docs/results/storymotion-attention.jpg)](docs/results/storymotion-attention.mp4) | [![storymotion learning recreation](docs/results/storymotion-learn-dxtv.jpg)](docs/results/storymotion-learn-dxtv.mp4) |

Click a poster to play the video. The last one is a study exercise (a reference reel's layout and timing re-measured and rebuilt with new assets), published without audio.
Also in this repo: [`storymotion/`](storymotion/), a second skill for calm one-phrase-per-card voice reels.

## Motion Graphics Master v2 — autonomous studio (in progress)

The v2 direction upgrades the **root Motion Graphics Master skill**, not the separate `storymotion/` skill. The target workflow accepts a topic, script, voice file or raw footage; the Director makes routine creative decisions, maps spoken beats to visible events, merges or splits shots by meaning, and aims to deliver a finished MP4 with measured QA.

V2 foundation and the V3 creative-studio architecture are merged into `main`. The V4 reference-to-motion method and conservative film-source linter are now included; full autonomous topic/script/voice production and premium human review remain staged. See [the V4 master build and acceptance gates](docs/V4_MASTER_BUILD.md). Run the [V4 real-world user test protocol](docs/V4_USER_TEST_PROTOCOL.md) before treating the skill as production-ready.

- **Input router**: `scripts/route.py` detects topic/script/voice/footage mode, format and an estimated duration. A user voice remains the timing authority.
- **Voice + alignment**: `scripts/voice.py` synthesizes English narration with local Kokoro (`am_liam` default), then `scripts/align.py` aligns word timings with faster-whisper and optional energy-onset snapping. Model weights are not bundled.
- **Beat map**: `scripts/beat_map.py` extracts candidate names, numbers, objects, actions and contrast words, and can fail a plan with unclaimed candidate beats.
- **Resumable render**: `scripts/render.py` uses Remotion's composition metadata API, renders frame chunks, fingerprints project inputs, validates cached/final MP4s, and has a CI integration test proving chunk reuse and source-change invalidation.
- **Draft QA**: `scripts/qa_check.py` reports stream/duration checks and optional pixel-change samples around beat frames. Pixel changes are only a proxy, not proof of semantic correctness.
- **Autonomous direction**: `references/director.md` defines ten stages and the one-question rule; `references/agents/` contains narrow specialist briefs.
- **Style packs**: `styles/` includes Royal Cream, Swiss Clean, Soft Pastel Tech and Editorial Paper, all light-first.
- **Reference grammar**: `references/REFERENCE_TO_MOTION.md` plus `scripts/reference_grammar.py` turn timestamped, confidence-labelled shot observations into reusable `STYLE_GRAMMAR.md` files; the example profile is explicitly synthetic. This is a guided evidence workflow, not automatic video understanding.

This is a staged implementation, not a claim that the complete v2 vision is already shipped. Kokoro synthesis/alignment, the full tested device library, semantic beat verification, measured sound automation, full autonomous critic loop and three-input release gate remain open. See [the implementation status and phase gates](docs/V2_IMPLEMENTATION_STATUS.md).

A separate [manual audiovisual benchmark workflow](.github/workflows/audiovisual-benchmark.yml) renders the same visual film with Kokoro English narration, faster-whisper word alignment, timed captions, a clearly labelled test-only music/SFX bed, and measured final audio checks. Run it from GitHub Actions → Audiovisual golden benchmark → Run workflow. It is an engineering QA fixture, not a production soundtrack or a claim of Urdu/Hindi TTS support.

## Autonomous Creative Studio V3 (in progress)

The root skill now has a machine-readable studio project contract and a first set of deterministic 2D/2.5D world-staging primitives. V3 adds:
- Five-route creative concept discovery and route scoring guidance.
- 50 structured creative blueprints across 14 families (design prompts, not prebuilt components), validated against the registered motion library.
- Per-film Visual Bible before scene construction.
- Eight visual-world systems and a 2D → 2.5D → selected 3D rendering ladder.
- Asset provenance/licence contract and separate sound buses.
- Semantic QA policy that explicitly distinguishes pixel change from meaning.
- `schemas/studio-project.schema.json`, `scripts/studio_check.py`, `scripts/storyboard_check.py` and `scripts/critic_check.py`.
- An 11-stage evidence-backed production ledger (`scripts/pipeline_state.py`) that resumes work, blocks unmet approvals and invalidates downstream results when upstream inputs change.
- An 11-stage evidence-backed production ledger (`scripts/pipeline_state.py`) that resumes work, blocks unmet approvals and prevents downstream PASS claims before upstream gates.
- `assets/kit/worlds.tsx`: WorldGround, DepthLayer, HeroStage, HeroReveal, MiniatureWorld, DataTheatre, ProcessWorld and KineticEditorial.

This is a substantial production architecture and validation layer, not yet full autonomous topic-to-MP4 orchestration. The world components now pass TypeScript checking and a 90-frame Remotion 4.0.550 H.264 smoke render in CI, with the resulting MP4 inspected by ffprobe. This verifies they compile and render, not that the visuals are premium or semantically correct. True 3D integration, semantic vision verification, end-to-end orchestration, automated audio ducking, and the three-input release benchmark remain future gates. See [V3 build status](docs/AUTONOMOUS_STUDIO_V3.md).

## New: Look Lock (2-3 AI images carry a whole video) + storymotion templates
- `references/ai-asset-sheets.md`: the skill writes 2-3 image prompts (A hero/character sheet, B grounds + graphic parts, C one style frame); you paste them into any image generator, `scripts/split_sheet.py` cuts the sheet into cut-outs. Motion, graphs and type stay code.
- `references/motion-map.md`: every visual kind -> motion recipe -> how it is reviewed.
- `scripts/style_match.py`: after the build, compares QA stills with the style frame (palette dE, brightness, side-by-side board).
- `storymotion/` now has 9 reel templates: T2-T4 with proof recreations (`storymotion/references/templates/`), T5-T9 as specs, a typed-key kit with soft typing ticks, and hero motion rules (slow arrival, idle drift, corner stars).

## New in V6: art direction (colour, type, ground, captions, real logos, diagrams, smoothness)
V5 got the timing right; a user still rejected a film as "a generic template": flat background, top caption band,
no real logos, cards that seemed to stick. V6 fixes the look, not only the motion.
- **14 contrast-checked themes** (`assets/kit/themes.json`, `theme_check.py`): 60-30-10 colour, one accent that
  means something, a display + text font pair, radius and caption style per look. Pick by mood, then change one thing.
- **11 new OFL type families**: Geist, Geist Mono, Space Grotesk, Sora, Unbounded, Manrope, Syne, Instrument Sans,
  Fraunces, Anton and DM Serif Display, all loaded by `fonts.ts` → `FONT[key]`.
- **Designed backgrounds** (`bg.tsx`): mesh, studio, edge, grid, paper and dots. They drift, carry grain, put their
  brightest light behind the subject, and use no blur filters, so Studio previews stay smooth on a 4 GB GPU.
- **Captions that are design, not a band on top** (`captions.tsx`): center-pill, center-color, highlighter, box,
  karaoke, lower and none. Each shows ≤ 3 words, every word on its spoken frame. `plan_check` fails a top band.
- **Real logos** (`logo.py` → Simple Icons): unaltered marks, the brand colour, credits logged. `LogoBadge` gives the
  mark depth; `Slab` makes UI cards objects with an edge. `plan_check` fails a brand the voice names with no mark.
- **Diagrams** (`diagram.tsx`): `Flow`, `Loop` and `Stack`; edges draw, then dots flow along them on the verbs.
- **Smoothness, measured** (`smooth_check.py`): finds 1-frame jumps and freezes. Kit `track()` starts every move
  from rest with ease-in-out. `FastBlur` runs only in the final render.
- **The reference bar** (`bar_check.py`): pace, motion, fill, colourfulness and palette compared with a reference
  you like, plus a side-by-side board. `shot_find.py` searches a video-shotcraft shot library by meaning.
- New reference: [`references/art-direction.md`](references/art-direction.md).

## New in V5: what is said is what is seen
- **Five ways in**: a topic, a script, a script with your own visual notes, a talking head, or raw footage. The skill
  routes each through the same four stages: script → visual plan → build → check.
- **Script master** for topic-only requests: research with two sources per fact, hook patterns, a natural pass and an
  explainer pass (one spine, why before how, one running example), then `script_check.py` fails AI phrasing, announcing
  transitions, over-long lines and hooks, and hands a paste-ready block to your TTS.
- **Word sync, checked three times**: every number and name in the voice needs a cue in the plan (`sync_check.py plan`),
  a `wf()` in the code (`code`), and a real picture change within −3…+6 frames of the word in the render (`render`).
  `sync_check.py vo` diffs what the voice said against the script; `plan` also flags metronome cadence and long stretches with no change.
- **Your visual notes win**: a shot marked `Source: user` keeps your words and skips the design checks.
- **Taste memory**: `taste/verdicts.md` holds your reactions (with kinds: your words, seen once, verified twice); the skill reads the nearest one before every film.
- **New render checks**: an empty first frame (the thumbnail) and a flat opening are flagged.
- **Measured structure**: section lengths from 119 professional brand films, launch-film rhythm from 21 more.
- **A blind benchmark** (`benchmark/`): three fixed briefs, a no-skill baseline, and a page you judge without knowing which version made what.

## New in V4: directed, measured motion

V3 gave the agent heavy moves; V4 gives it a director's judgment and pro timing. Studied from
[motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) (4,288 moves measured in 53 professional films,
Apache-2.0) and folded into our Remotion engine; plan and credits in [`docs/V4_PLAN.md`](docs/V4_PLAN.md).

| | V3 | V4 |
|---|---|---|
| Easing | 6 guessed curves | **12 measured eases** (`M.softLand`, `M.snapSettle`, `M.accelExit`, `M.popOver`…) with their measured frame counts (`MF`) |
| Timing | guessed tables | measured medians: move 10 f, entry 12 f, opacity 6 f, exit 13 f, CTA 6 f, stagger 1–3 f uneven |
| Camera | keyframes + one ease | `snapZoom` (one-frame snap + tail), `dive` (constant-octave zoom), `pushFor` (push size by duration) |
| Direction | world + hero | `Idea` with two rejected alternatives, a screenshot-worthy `Hero moment` built first, one film `System` (clock, blur grammar, accent meaning) |
| Emphasis | every shot alike | `Weight` 1/2/3 per shot, at most a quarter are "the point" (plan_check enforces it) |
| Taste | AI-look tells | + "Never ship" list, the default-mind questions, when a "tell" is right |
| QA | motion numbers | + `film_lint.py` (page chrome, HUD counters, emoji, tracked caps, nondeterminism) and render gates G0/G2/G3 in `motion_check.py`; honest `NOTE.md` instead of self-certification |

## New in V3

| | V2 | V3 |
|---|---|---|
| Building blocks | primitives only; every agent re-invents each shot | **30 moves** (`assets/kit/moves/`): crash zoom, 3D space tour, particles that form words, dolly-through, beat-flip cascade, exploded view, map route, chart that draws itself…; typed props, aspect-aware 9:16 + 16:9, catalog `references/moves.md` |
| Music-led | none | `beats.py` → shots on bar lines, `beatF(n)` for hits |
| Taste | premium.md | + `taste.md`: the "AI look" tells (purple/cyan gradients, neon glow, aurora blobs) and their fixes; palettes retuned |
| QA | contact sheet + mix | + `motion_check.py` (motion, dead air, focal fill; calibrated on 6 reference reels); ambient camera drift by default |
| Gallery | none | `gallery/index.html`: every move in both aspects (previews rendered by `gallery/lab/previews.mjs`) |

Benchmarks (music-led 16:9 and 9:16 films beat V2 on motion and focal fill; numbers and what is still better done by
hand): [`docs/V3_NOTES.md`](docs/V3_NOTES.md).

## New in V2

| | V1 | V2 |
|---|---|---|
| Storyboard | one visual per sentence (forced) | shots by meaning: split a line, hold one picture over several lines (`B3 · L2-4`); V1 plans still pass |
| Direction | every input treated as an explainer | mode (explainer, documentary, product, talking head, podcast, tutorial, promo) + mood arc picked from the input |
| Media | "use legal assets" (unchecked) | `media.py`: search NASA, Openverse (images + SFX, no key) and Pexels (free key), look at a thumbnail sheet, download, rights manifest, `check` gate, credit lines |
| Sound | volumes set by number | `musicBed` ducking under speech; `mix_check.py` measures the real render (−14 LUFS, true peak, voice over bed, dead air) |
| Style | this repo's taste only | `ref_study.py` measures your reference videos (cuts, motion, holds, colours, loudness, hits/s) → your `STYLE_PROFILE.md` |
| Raw footage | trimmed into jump cuts | continuous by default: zoom in/out, captions inside the frame, cutaways |
| QA | contact sheet + critic | + generic-output check, polish pass, fallbacks when an agent has no vision or subagents |

Benchmarks and test results: [`docs/TEST_STRATEGY.md`](docs/TEST_STRATEGY.md). Design notes: [`docs/`](docs/).

## Creator raw → motion edit (before/after mode)

Give it **raw talking-head footage** instead of a script. By default the take stays **continuous** (nothing cut);
the edit is zoom in/out on emphasis, captions inside the video frame, cutaways and motion graphics, shown as a
before/after Reel for selling an editing service. Cut-down mode (below) is for raw with retakes or dead air.


1. **Watch the raw first**: contact sheet + transcript.
2. **Cut-down mode only — paper edit with `raw_review.py`**: it groups retakes and keeps the most complete take, drops false starts and
   "um"s, cuts every pause over 0.35 s **by ear** (audio energy, because Whisper timestamps stretch over pauses),
   and trims dangling "so…/and…". It writes a `review.md` with KEEP/DROP and the reason for each line; you
   override anything in `cuts.txt`.
3. **Build** with the before/after kit:
   - raw and edited cards play the same cut list in sync;
   - a source timecode under the raw card jumps at every cut, so viewers see what was removed;
   - two-tier captions: a small setup line plus a big punch word that pops in 1–2 frames when spoken;
   - flash punch-ins and focus brackets;
   - cutaways on numbers and nouns.
4. **Mix:** music bed under the voice, SFX on visual changes, master at −14 LUFS.

The style numbers come from measuring 7 successful before/after Reels, not from guessing:
- a visual change every 1.3–3.4 s;
- 3.1–4.1 spoken words/s after the edit;
- pauses under 5 % of runtime;
- −14 LUFS.

The demo uses NASA public-domain raw interview footage (not affiliated with or endorsed by NASA).

## Why this exists

Ask an AI agent for a "motion graphics video" and you usually get the same thing: cards popping in a void,
a wipe between every scene, the voice-over pasted on screen as captions, the same slow zoom everywhere,
and confetti to make it feel "premium". It looks AI-made.

**motion-graphics-master fixes the part that actually decides quality: the visual plan.** Before code, the
agent understands the whole story, directs semantic beats, merges or splits shots where meaning changes, explores
distinct visual mechanisms for key beats, and keeps the film inside a coherent visual world. It verifies each shot:

1. **plan gates**: structured V4 plans use `visual_compile.py` to check semantic beat coverage, authored objects, render descriptors, timing, shot weight and the frame-specific hero moment. Legacy V1/V2 text plans remain compatible through `plan_check.py`.
2. **five visual tests** per shot:
   - **Mute test:** a stranger can tell the point with the sound off.
   - **Show HOW, not THAT:** the picture shows the mechanism, change or comparison, not just a label or a logo.
   - **One focal object:** it fills 50–80 % of the width.
   - **Chained:** each scene grows out of the previous frame.
   - **Not flat:** field → object with a real shadow → words.

   An honest `?` on any test fails the check and forces a redesign.

Only then does it build, check a labelled contact sheet, and hand the sheet to a critic subagent.

## What you get

| You give | You get |
|---|---|
| a topic ("how LEGO started") | a fact-checked script (2 sources per fact), voice timing, a verified visual plan, a Remotion project, sound effects, a QA contact sheet, Remotion Studio open and ready to render |
| a script | the same, keeping your exact words |
| your own voice-over / TTS | scene timing keyed to every spoken word (`words.json`) |

- **Formats:** 9:16 (YouTube Shorts, Instagram Reels, TikTok) and 16:9 (YouTube, explainers, product promos).
- **Video types:** story Shorts, animated explainers, history and business stories, product videos.
- **Never renders on its own.** It opens Remotion Studio and you press Render.

## How it works

| # | Step | Gate |
|---|---|---|
| 1 | **Script**: topic → facts with 2 sources, a hook of 14 words or fewer, one sentence per line | every line has one job |
| 2 | **Timing**: your voice → `words.json`; `voice_check.py` finds noise bursts, clicks and dead air | 0 issues |
| 3 | **Visual plan**: Visual Bible + semantic beats + scenes cut by meaning; explore distinct concepts for key beats, budget shot weight and name the hero frame | `visual_compile.py` = PASS |
| 4 | **Self-verify**: mute, mechanism, focal hierarchy, continuity and depth on every shot | all ✓ |
| 5 | **Assets**: real and legal only (official logos, real screenshots, licensed photos); never emoji, never fake UI | every asset exists |
| 6 | **Build**: `new_project.py` scaffold + kit (camera with motion blur, parallax, materials, shadows, light sweep, blur-in words, counters, rings) | `tsc` passes |
| 7 | **Sound**: 4–10 SFX on visual events only, quiet music optional | volumes in range |
| 8 | **Verify on screen**: parallel stills → labelled contact sheet → fix → critic subagent → fix its top 3 | QA checklist |
| 9 | **Deliver**: Remotion Studio opens | you render |

### Fast lane: half the wall time, same quality
The slow steps run in parallel:
- The voice (TTS + alignment) runs in the background while the plan and the film are built on estimated timing.
- One cheap side worker makes the SFX and the captions.
- The critic reviews while Studio opens.
- QA stills render 3 at a time, so a full 27-frame re-check takes about 15 s.

The plan and the film are never split across workers, because one author keeps one world coherent.

### Token discipline
References are read only at the step that names them, and scripts do the mechanical work: scaffold, timing, plan
lint, stills and the contact sheet. In testing, an agent wrote a complete 7-sentence plan after reading 3 files.

## Tested, not just written

The skill was built test-first:
1. **Without the skill**, an agent planned a LEGO Short:
   - 4–6 things per sentence;
   - a wipe between every scene;
   - captions repeating the voice;
   - the same push-in every time;
   - dust and confetti as decoration;
   - guessed timings.
2. **With the skill**, a fresh agent produced:
   - one workbench world with a wooden duck as the travelling hero;
   - zero wipes;
   - a PASS from the linter on the first try.
3. Its remaining weaknesses were turned into new checks.

The hero image above shows frames from the real video built end to end with it.

## Install

### Fastest: Skills CLI

Run from the project where you want the skill available:

```bash
npx skills add synthixx/motion-graphics-master-skill
```

Choose `motion-graphics-master` and the agents you use. Add `-g` for a user-wide install. Refresh CLI-managed installs with `npx skills update`.

### Native Gemini CLI install

```bash
gemini skills install https://github.com/synthixx/motion-graphics-master-skill --scope user
```

Use `--scope workspace` for a project-local install. Verify with `/skills list` and refresh with `/skills reload`.

### Curated installer for Claude Code, Codex, Gemini CLI and Cursor

This installer deliberately excludes the separate `storymotion/` skill:

```bash
git clone --depth 1 https://github.com/synthixx/motion-graphics-master-skill.git
cd motion-graphics-master-skill
python scripts/install_skill.py --agent all --scope user
```

On Windows use `py -3 scripts/install_skill.py --agent all --scope user`. Add `--update` to replace an existing install after keeping a recoverable backup in a sibling `skills-backup/` folder (outside the skills folder, so agents never load it as a second skill).

See [platform paths, manual setup and verification](docs/PLATFORM_COMPATIBILITY.md).

### Requirements

- Node.js 18+ for Remotion projects and rendering.
- Python 3.10+.
- FFmpeg and ffprobe on PATH for render, media and audio QA.
- Optional task-specific packages include Pillow, NumPy, soundfile and faster-whisper.
- Optional `PEXELS_API_KEY` for Pexels B-roll. No paid API key is required for core planning.

**Important:** this is an Agent Skill, not an MCP server; it does not expose an `mcpServers` endpoint. Skill discovery does not mean rendering dependencies or model weights are installed. See [the compatibility matrix](docs/PLATFORM_COMPATIBILITY.md).

## Repository layout
```
SKILL.md                 the loop, the five tests, the failure table, the QA checklist
references/
  modes.md               input → mode, mood arc, media mix, pacing
  visual-devices.md      meaning → picture catalog (~45 devices incl. footage, speaker-punch, caption-in-frame, hold)
  plan-format.md         V2 beat-led shots + V1 template + a real worked example
  media.md               B-roll director, SFX, music, rights manifest
  style-profile.md       learn a look from reference videos; learn by recreating
  moves.md               generated move catalog (scripts/moves_catalog.py --check)
  taste.md               the AI-look tells and their fixes
  premium.md             the anti-flat contract in numbers: timing, easing by purpose, depth, scale, text
  creator-raw-motion-edit.md   raw talking-head → creator edit / before-after showcase
  script.md · sound.md · critic.md
assets/kit/mg.tsx        motion primitives for Remotion (pure functions of the frame, deterministic)
assets/kit/moves/        30 aspect-aware moves (meta + props + demo); look.ts · fx.tsx · stage3d.tsx · kinetic.tsx engine
gallery/                 index.html (static move gallery), lab/ (stills.mjs, previews.mjs), moves.json
assets/template/         tsconfig, remotion.config, qa-stills.mjs (parallel stills)
assets/kit/before-after.tsx   synced raw/edited cards, cut audio, two-tier captions, focus brackets, flash punch
assets/fonts/            Inter, JetBrains Mono, Bebas Neue, Instrument Serif (SIL OFL 1.1)
scripts/                 new_project.py · est_timing.py · plan_check.py · sheet.py · voice_check.py · splice_line.py
                         media.py (search/look/get/check/credits) · mix_check.py · ref_study.py
                         raw_review.py · cut_list.py   (raw footage → best takes, silence cuts, cut list)
                         beats.py · motion_check.py · moves_catalog.py   (V3)
docs/                    V2 audit, reference research, architecture + decisions, test strategy + results
```

## FAQ

**Does it work with other agents (Codex, Cursor, Gemini CLI)?**
`SKILL.md` follows the open Agent Skills format, and everything else is plain Markdown and Python. Any agent that can
read a skill folder and run scripts can follow it.

**Do I need a voice-over first?**
No. `est_timing.py` makes placeholder timing so you can plan and build. Drop in the real voice later: scenes are keyed
to sentence and word timing, so they move with it.

**Can I use my own brand, channel rules or voice?**
Yes. Put them in a channel file or a small overlay skill. The skill reads that first, and your rules win.

**Is the output free to use commercially?**
The skill is MIT. Remotion has its own license: free for individuals and small teams, while larger companies may need a
paid license.

## Contributing
New visual devices, better checks and worked examples are welcome. Open an issue or a PR. If this skill saved you a
weekend of keyframing, a ⭐ helps other creators find it.

## License
Code and docs: [MIT](LICENSE). Fonts: Inter (© The Inter Project Authors), JetBrains Mono (© The JetBrains Mono
Project Authors), Bebas Neue (© Dharma Type) and Instrument Serif (© The Instrument Serif Project Authors), SIL Open Font License 1.1 (`assets/fonts/OFL.txt`).

<sub>Keywords: Claude Code skill, Agent Skills, AI video generation, motion graphics, Remotion, script to video,
text to video, animated explainer, YouTube Shorts, Instagram Reels, TikTok, faceless video, storyboard, scene plan,
React video, AI agent, video editing, auto editing, silence removal, jump cuts, captions, before and after, talking head.</sub>
