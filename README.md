<div align="center">

# Motion Graphics Master

### The autonomous AI motion graphics skill and open-source AI video editor (Synthixx Studio) for Claude Code, Codex, Gemini CLI and Cursor

**One line in, a finished video out.** Give your AI agent a topic, a script, a voice-over or raw footage.
It writes, storyboards, designs, animates, scores and checks a premium motion graphics video in Remotion,
with measured quality gates so it never ships the flat "AI-made" look.

[![Claude Code](https://img.shields.io/badge/Claude_Code-skill-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://docs.claude.com/en/docs/claude-code/skills)
[![Codex](https://img.shields.io/badge/Codex-ready-111111?style=for-the-badge)](docs/PLATFORM_COMPATIBILITY.md)
[![Gemini CLI](https://img.shields.io/badge/Gemini_CLI-ready-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)](docs/PLATFORM_COMPATIBILITY.md)
[![Cursor](https://img.shields.io/badge/Cursor-ready-000000?style=for-the-badge&logo=cursor&logoColor=white)](docs/PLATFORM_COMPATIBILITY.md)
[![Remotion](https://img.shields.io/badge/Remotion_4-React-0B84F3?style=for-the-badge&logo=react&logoColor=white)](https://www.remotion.dev)

[![Autonomous](https://img.shields.io/badge/autonomous-brief_%E2%86%92_video-D97757)](#how-it-works)
[![60 fps](https://img.shields.io/badge/motion-60_fps-18A058)](#why-it-does-not-look-ai-made)
[![QA gates](https://img.shields.io/badge/QA_gates-depth_%C2%B7_rhythm_%C2%B7_fill_%C2%B7_mix_%C2%B7_a11y-0B84F3)](#why-it-does-not-look-ai-made)
[![Formats](https://img.shields.io/badge/9%3A16_%C2%B7_16%3A9-Shorts_%C2%B7_Reels_%C2%B7_TikTok_%C2%B7_YouTube-222)](#what-it-makes)
[![Sound](https://img.shields.io/badge/SFX-CC0_recordings,_on_the_frame-7A5AF8)](#features)
[![Release](https://img.shields.io/github/v/release/synthixx/motion-graphics-master-skill?color=D97757&label=release)](https://github.com/synthixx/motion-graphics-master-skill/releases)
[![Last commit](https://img.shields.io/github/last-commit/synthixx/motion-graphics-master-skill?color=18A058)](https://github.com/synthixx/motion-graphics-master-skill/commits/main)
[![License: MIT](https://img.shields.io/badge/License-MIT-red.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/synthixx/motion-graphics-master-skill?style=social)](https://github.com/synthixx/motion-graphics-master-skill/stargazers)

[![Motion Graphics Master Skill on AI Agents Listing](https://aiagentslisting.com/motion-graphics-master-skill/badge.svg?claim=e03b0cbfff7efc57505d482fd08dbba1)](https://aiagentslisting.com/mcp/motion-graphics-master-skill)
[![Motion Graphics Master score on AI Agents Listing](https://aiagentslisting.com/motion-graphics-master-skill/badge.svg?variant=score)](https://aiagentslisting.com/mcp/motion-graphics-master-skill)
[![Security: A — Skills Directory](https://www.skillsdirectory.com/api/skills/synthixx-motion-graphics-master/badge)](https://www.skillsdirectory.com/skills/synthixx-motion-graphics-master)

<a href="docs/results/karak.mp4"><img src="docs/results/karak.gif" width="300" alt="AI motion graphics film made by the Motion Graphics Master skill: a drop of tea becomes an app icon, a timer dial, a photoreal cup in the sun and the full stop of the name Karak"></a>

<img src="docs/results/barish.jpg" width="760" alt="Six frames of Barish, an AI motion graphics short: a rain warning on a phone, a yellow umbrella that opens, a photoreal wet lane with a walking woman, roofs from above, a chat bubble and the name">

**Newest (V16): it looks at your computer first, then fetches the real things.** "Barish", 12 s: one yellow umbrella is the app icon, a real umbrella in a wet lane, a dot between
the roofs and the dot of the name. One 3D shot of 2.3 s with a real walking figure and photographed walls, the rest 2D, because that is what a ten-year-old graphics card can carry.
Build it: `python film/people.py film/barish/plates/mother --hold umbrella`, `python film/barish/plate_lane.py`, `python film/mix.py film/barish`, `node film/render.mjs film/barish`.
[Spec](film/barish/spec.md). Barish is a made-up app. Music: "Laundry On The Wire" by HoliznaCC0 (CC0).

**V15: the film engine.** "Karak", 13.5 s, made from a one-page [spec](film/karak/spec.md): one drop of tea is the icon, the dial, a path-traced
cup in real sunlight and the full stop of the name. No cuts, true motion blur, recorded sounds on every contact, light theme.
[Watch with sound (MP4)](docs/results/karak.mp4). Karak is a made-up app. Music: "Something In the Air" by HoliznaCC0 (CC0).

<a href="docs/results/synthixx-studio-live.mp4"><img src="docs/results/synthixx-studio-live.gif" width="480" alt="Synthixx Studio, an open-source AI video editor: several AI agents connected over MCP move real cursors across the timeline, pick sounds, drag them onto the beat, claim lanes, and wait for your approval before anything renders"></a>

**V14: Synthixx Studio, an open-source video editor your AI drives.** This 32 s film is a real 60 fps screen
recording of the Studio while four AI agents edit it over MCP: cursors cross the real timeline, drop 22 sounds on the beat,
claim lanes and wait for your yes. Nothing is scripted. [Watch with sound (MP4)](docs/results/synthixx-studio-live.mp4).
The Studio also lives in its own repo: [synthixx/synthixx-studio](https://github.com/synthixx/synthixx-studio).

<a href="docs/results/jarvis-white.mp4"><img src="docs/results/jarvis-white.gif" width="300" alt="AI motion graphics film made by the Motion Graphics Master skill: a white UI world where one blue dot becomes a chat box, a flight booking, a real OpenAI card, a to-do list, a dark-mode toggle, a GitHub repo card and a permission dialog, with the camera moving in every direction"></a>

**V13: "Is AI becoming Tony Stark's JARVIS?"**, a 32 s 9:16 explainer on a clean white UI. One blue dot is
carried from scene to scene, the cursor shows only when the AI acts, real logos, no captions, 60 fps.
[Watch with sound (MP4)](docs/results/jarvis-white.mp4). Music: "Super Power Pop Rock" by Kara Square, CC BY 3.0.

<a href="docs/results/tally-glass.mp4"><img src="docs/results/tally-glass.gif" width="300" alt="AI motion graphics app promo made by the Motion Graphics Master skill: a typed headline on frosted glass, a notification that becomes a shopping list, a custom cursor ticks items, a split-the-bill menu opens, and the app icon lands"></a>

**Made with this skill from a one-paragraph brief:** a 15 s app promo for "Tally", a made-up shared shopping list.
Glass over a defocused wallpaper, one object that keeps changing shape, a custom cursor, a sound on every UI event,
60 fps. [Watch with sound (MP4)](docs/results/tally-glass.mp4)

</div>

## What it is

Motion Graphics Master is an open-source **Agent Skill** that turns an AI coding agent into a motion designer.
It is a folder of instructions, a Remotion animation kit and Python checks. The agent reads it and then does the whole
job on its own: script, voice timing, storyboard, art direction, animation code, sound design and quality control.
You review the film in Remotion Studio and render it.

It works with **Claude Code, OpenAI Codex, Gemini CLI and Cursor**, and with any agent that can read a skill folder and run scripts.

## How a film is made

0. **Your computer**: `film/start.py machine` times it and picks the kind of film: all 2D, 2D with one 3D shot, or 3D.
1. **Spec**: one hero object, its chain of states, every size, colour, beat, curve and sound written down first (`references/film-spec.md`, checked by `scripts/spec_check.py`).
2. **Hero shot**: a strong 2D frame, or one photoreal shot in Blender Cycles (`film/plate.py`) with real surfaces, props and skies fetched by name (`film/assets.py`, CC0) and real walking people (`film/people.py`).
3. **Film**: a pure function of time, 1-16 sub-frames of true motion blur per frame (`film/render.mjs`).
4. **Sound**: CC0 recordings and slow music with beat maps, each hit on its contact frame (`film/sounds.py`, `film/mix.py`).
5. **Look, fix, render**: contact sheet, frame strips of every handoff, then the mp4.

Needs Node 18+, Python 3.10+, ffmpeg and Chrome, on Windows, macOS or Linux. The first line installs the rest, Blender included (about 350 MB, in its own Python). Then rebuild Karak from source:

```bash
python film/start.py doctor --fix
python film/karak/plate_cup.py        # the 3D frames; stop and start as you like, it resumes
python film/mix.py film/karak         # the sound
node film/render.mjs film/karak       # film/karak/out/film.mp4
```

## What it makes

| You give | You get |
|---|---|
| a topic ("how LEGO started") | a fact-checked script (2 sources per fact), voice timing, a storyboard, a Remotion project, sound, a QA contact sheet |
| a script or a voice-over | the same, keyed to every spoken word (`words.json`) |
| one line ("15 s promo for my app") | a music-led promo cut on the beat, with real UI, a custom cursor and an end card |
| raw talking-head footage | a creator edit: zooms on emphasis, captions inside the frame, cutaways, or a before/after Reel |

- **Video types:** app and product promos, SaaS feature demos, animated explainers, documentary and history stories, story Shorts, creator edits.
- **Formats:** 9:16 (YouTube Shorts, Instagram Reels, TikTok) and 16:9 (YouTube, launch films, explainers); a film can be re-composed for both, never just cropped.
- **Any look:** the agent designs a new look for each film (glass, clay, paper, editorial, dark product, a mix, or something new). The only thing it is not allowed to make is flat.

## Why it does not look AI-made

Ask an agent for "a motion graphics video" and you usually get cards popping in a void, a wipe between every scene
and captions that repeat the voice. This skill measures that look and fails it before you ever see it:

| Gate | What it catches | Calibrated on |
|---|---|---|
| `depth_check.py` | a camera that never travels, layers that never part (flat design) | 12 professional UI reels |
| `rhythm_check.py` | dead holds, too much stillness, cold cuts, low fps | 11 professional 15 s promos |
| `fill_check.py` | a small card on an empty frame | 12 professional UI reels |
| `smooth_check.py` | 1-frame jumps and freezes ("cards get stuck") | |
| `motion_check.py` | empty first frame, flat opening, end card held too long | 6 reference reels |
| `mix_check.py` | loudness and true peak (−14 LUFS, ≤ −1 dBTP) | streaming targets |
| `a11y_check.py` | flashes (WCAG 2.3.1) and missing captions | WCAG 2.1 |
| `film_lint.py` | fake placeholder UI, HUD counters, emoji, whoosh SFX | |

The Tally promo above measured **camera 63 %, parallax 75 %, still 17 %, focal fill 0.87, −14.8 LUFS, 0 flashes**:
every gate passed. Its first render failed three of them; the fixes it learned are written into the skill
([`references/design-styles.md`](references/design-styles.md)).

## How it works

| # | Step | Checked by |
|---|---|---|
| 1 | **Script**: research with 2 sources per fact, a short hook, one idea per line | `script_check.py` |
| 2 | **Timing**: your voice or TTS → word timings; music → beat grid and energy map | `voice_check.py`, `beats.py` |
| 3 | **Storyboard**: shots cut by meaning, a hero moment, a look designed for this film | `plan_check.py`, `sync_check.py` |
| 4 | **Self-test**: mute test, show how not that, one focal object, connected shots, designed space | the five tests |
| 5 | **Media**: real logos, licensed images, music and SFX with a rights record for every file | `media.py check` |
| 6 | **Build**: Remotion project from the kit (3D camera, shared-element morphs, real UI, measured easing) | `tsc`, `film_lint.py` |
| 7 | **Sound**: music bed plus a short sound on every visual event, mixed to −14 LUFS | `mix_check.py` |
| 8 | **Verify**: contact sheets, the gates above, a critic pass on the exact render | `release_gate.py` |
| 9 | **Deliver**: Remotion Studio opens with the film ready to render | you |

## Features

- **Direction:** an idea with rejected alternatives, a hero moment built first, shot weights, a Visual Bible per film.
- **Design kit:** defocused wallpaper grounds, frosted glass, real-fidelity app UI (windows, notifications, menus, composer, dock), a brand cursor on curved paths, lens reveals, typed headlines with a marker highlight.
- **One-take continuity:** one object becomes the next (`SharedElement`), the camera pushes to what matters and pulls back.
- **30 ready moves:** crash zoom, 3D space tour, particles that form words, dolly-through, exploded view, map route, charts that draw themselves, all in 9:16 and 16:9.
- **Motion:** 12 eases measured from 53 professional films, 60 fps for promos, motion blur only where speed earns it.
- **Art direction:** 14 contrast-checked themes, 15 open-licence font families, designed captions, real brand logos.
- **Sound:** beat-synced cuts, a word-aware music bed, 12 bundled CC0 UI sounds (typing, click, land, notify, open, end); camera moves stay silent.
- **Media with rights:** NASA, Openverse and Pexels search, a licence record for every file, credit lines for your description.
- **Creator edits:** raw talking-head → best takes, silence cuts by ear, captions inside the frame, before/after Reels.
- **Memory:** your reactions become guards, so a rejected look is not repeated.
- **Accessibility and languages:** flash limits, captions, Urdu and Arabic-script right-to-left text.

## Synthixx Studio: the open-source AI video editor (first choice)

The skill uses its own render engine and editor, **Synthixx Studio**, which lives in its own repo, [synthixx/synthixx-studio](https://github.com/synthixx/synthixx-studio). `engine.py setup` clones it into `engine/` for you. Any AI that speaks **MCP** (Claude Code, Codex, Gemini CLI, Cursor) can edit live in it: agents get named cursors, claim lanes, pick and drop sounds on the beat, and propose edits you accept or reject. It is the default for every film; Remotion or another editor is used only when you ask.

```powershell
python scripts/engine.py setup            # clone the Studio repo, npm install, GSAP from npm, engine check (add --models for the voice models)
python scripts/engine.py studio           # the editor dashboard on http://localhost:5050
python scripts/engine.py mcp              # lets Claude Code (or any MCP client) edit live in the Studio
```

Nothing is built or rendered behind your back: the agent writes `storyboard.md` and you approve it, the video is built and plays **live in the Studio preview with no encode**, and the render unlocks only after you watched it and said OK. Any later edit asks for a new approval. The gate is enforced in the engine itself (exit code 3), not just in the instructions.

## Install

### Fastest: Skills CLI

```bash
npx skills add synthixx/motion-graphics-master-skill
```

Choose `motion-graphics-master` and the agents you use. Add `-g` for a user-wide install. Update with `npx skills update`.

### Gemini CLI

```bash
gemini skills install https://github.com/synthixx/motion-graphics-master-skill --scope user
```

Use `--scope workspace` for a project-local install. Verify with `/skills list`.

### Curated installer for Claude Code, Codex, Gemini CLI and Cursor

```bash
git clone --depth 1 https://github.com/synthixx/motion-graphics-master-skill.git
cd motion-graphics-master-skill
python scripts/install_skill.py --agent all --scope user
```

On Windows use `py -3 scripts/install_skill.py --agent all --scope user`. Add `--update` to replace an existing install
(a backup is kept in a sibling `skills-backup/` folder). Paths and manual setup:
[platform compatibility](docs/PLATFORM_COMPATIBILITY.md).

### Requirements

- Node.js 18+ (Remotion), Python 3.10+, FFmpeg and ffprobe on PATH.
- Optional: Pillow, NumPy, soundfile, faster-whisper; a free `PEXELS_API_KEY` for Pexels B-roll.
- No paid API key is needed for planning, building or checking.

This is an Agent Skill, not an MCP server.

## Then just ask

```text
Make a 15 s promo for my app Tally, a shared shopping list for flatmates. 9:16, music, no voice.
```

```text
Turn this script into a 60 s animated explainer for YouTube: <paste script>
```

```text
Edit this raw talking-head clip into a Reel with captions and zooms: raw.mp4
```

## FAQ

**What is Motion Graphics Master?**
An open-source Agent Skill that lets an AI coding agent make finished motion graphics videos in Remotion on its own,
from a topic, script, voice-over or raw footage.

**Which AI agents does it work with?**
Claude Code, OpenAI Codex, Gemini CLI and Cursor. `SKILL.md` follows the open Agent Skills format; the rest is Markdown,
Python and TypeScript.

**Is there an open-source AI video editor that Claude Code can drive?**
Yes: [Synthixx Studio](https://github.com/synthixx/synthixx-studio), the editor this skill uses. Claude Code, Codex, Gemini CLI or Cursor connect over MCP and edit a real timeline live, with named cursors, claimed lanes and approval gates.

**How do I make an AI explainer video or YouTube Short with Claude Code?**
Install the skill, give your agent a topic or script, approve the storyboard, watch the live preview, then render. The skill writes the script, voice timing, visuals, sound and quality checks.

**Can it work as a Remotion or HyperFrames alternative?**
The Synthixx engine renders HTML and GSAP scenes to 60 fps video with FFmpeg and needs no React project. Remotion is still supported when you ask for it.

**Is it free?**
Yes. The skill is MIT-licensed. Remotion has its own licence: free for individuals and small teams, larger companies
may need a paid licence.

**Do I need to know motion design or video editing?**
No. The agent makes the creative decisions and runs the checks. You watch the result in Remotion Studio and render it.

**Does it make YouTube Shorts, Instagram Reels and TikTok videos?**
Yes: 9:16 at 1080×1920, and 16:9 for YouTube, from the same film.

**Do I need a voice-over first?**
No. It plans on estimated timing; drop the real voice in later and every scene moves with it. Music-only promos need no voice.

**Can it use my brand, logo and fonts?**
Yes. Put your rules in a channel file or a small overlay skill; your rules win. Logos come from Simple Icons or your files, unaltered.

**Is the output safe to publish?**
Every image, clip, track and sound is recorded with its licence, and the bundled UI sounds are CC0. Check the credit
lines it writes for your description.

## Gallery

<details>
<summary>More films made with this skill</summary>

| AI agent loop | Flamingo story | The skill's own promo (16:9) |
|---|---|---|
| [![AI agent loop motion graphic video](docs/results/ai-agent-loop.jpg)](docs/results/ai-agent-loop.mp4) | [![Flamingo story motion graphic video](docs/results/flamingo-v5.jpg)](docs/results/flamingo-v5.mp4) | [![Motion Graphics Master promo: a 3D camera over a designer's cutting mat](docs/results/promo-v11.jpg)](docs/results/promo-v11.mp4) |

Also in this repo: [`storymotion/`](storymotion/), a second skill for calm one-phrase-per-card voice reels.

| AI insaan | Attention |
|---|---|
| [![storymotion AI insaan reel](docs/results/storymotion-ai-insaan.jpg)](docs/results/storymotion-ai-insaan.mp4) | [![storymotion attention reel](docs/results/storymotion-attention.jpg)](docs/results/storymotion-attention.mp4) |

Click a poster to play.
</details>

## Repository layout

```
SKILL.md          the loop the agent follows, the five tests, the QA checklist
references/       direction, design styles, motion, sound, media, critic, taste
assets/kit/       Remotion kit: camera, 3D stage, continuity, UI parts, wallpaper, captions, 30 moves
assets/sfx/ui/    12 CC0 UI sounds copied into every new project
assets/fonts/     open-licence fonts (SIL OFL 1.1)
scripts/          scaffold, timing, beats, media, every QA gate, the installer
tests/            unit tests and Remotion render fixtures run in CI
docs/             compatibility, release notes, results
```

Release history: [CHANGELOG.md](CHANGELOG.md) · [V11 release notes](docs/V11_RELEASE_NOTES.md).

## Contributing

New moves, better checks and worked examples are welcome: open an issue or a pull request.
If this skill saved you a weekend of keyframing, a ⭐ helps other creators find it.

## License

Code and docs: [MIT](LICENSE). Fonts: SIL Open Font License 1.1 (`assets/fonts/OFL.txt`). UI sounds: CC0 (Kenney).
Third-party credits: [THIRD_PARTY.md](THIRD_PARTY.md).
Music in the demo films: "Super Power Pop Rock" by Kara Square, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)
([source](https://www.jamendo.com/track/1163228)).

<sub>Keywords: AI motion graphics, AI video agent, autonomous video editing, Claude Code skill, Codex skill, Gemini CLI skill,
Cursor, Agent Skills, Remotion, script to video, text to video, prompt to video, animated explainer, app promo video,
product launch video, YouTube Shorts, Instagram Reels, TikTok, faceless video, storyboard, glassmorphism, kinetic typography.</sub>
