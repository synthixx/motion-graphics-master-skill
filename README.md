<div align="center">

# Motion Graphics Master

<a href="docs/results/intro.mp4"><img src="docs/results/intro.webp" width="360" alt="One line in, a film out: a typed line becomes a dial that times the computer, a pencil that sketches the storyboard, a timeline, a finished film and the Synthixx mark"></a>

### One line in. A finished film out, made in front of you.

The **autonomous motion graphics skill** for **Claude Code, Codex, Gemini CLI and Cursor**. It asks once, then plans, animates, adds the sound and checks the film by itself, in **Synthixx Studio**, the video editor your AI drives while you watch. Free to use.
[Watch with sound (MP4)](docs/results/intro.mp4). Music: "Vintage" by HoliznaCC0 (CC0).

[![Release](https://img.shields.io/github/v/release/synthixx/motion-graphics-master-skill?color=D97757&label=release)](https://github.com/synthixx/motion-graphics-master-skill/releases)
[![License: free to use](https://img.shields.io/badge/license-free_to_use,_code_reserved-red)](LICENSE)
[![Claude Code skill](https://img.shields.io/badge/Claude_Code-skill-D97757?logo=claude&logoColor=white)](https://docs.claude.com/en/docs/claude-code/skills)
[![Stars](https://img.shields.io/github/stars/synthixx/motion-graphics-master-skill?style=social)](https://github.com/synthixx/motion-graphics-master-skill/stargazers)

<a href="https://www.skillsdirectory.com/skills/synthixx-motion-graphics-master"><img src="https://www.skillsdirectory.com/api/skills/synthixx-motion-graphics-master/badge" height="28" alt="Security: Grade A on Skills Directory"></a>
[![Motion Graphics Master Skill on AI Agents Listing](https://aiagentslisting.com/motion-graphics-master-skill/badge.svg?claim=e03b0cbfff7efc57505d482fd08dbba1)](https://aiagentslisting.com/mcp/motion-graphics-master-skill)

</div>

```bash
npx skills add synthixx/motion-graphics-master-skill
```

```text
Make a 15 s promo for my app Tally, a shared shopping list for flatmates.
```

The skill asks you one message of questions with its own guesses filled in (2D or 3D, format, length, style, real screens, voice or text), shows a sketch, builds the film in front of you, and gives you the file.

Made by [Jawad Zaheer Kyani](https://www.synthixx.com/founder), founder of [Synthixx](https://www.synthixx.com). Want the film without the work? [Synthixx makes it for you](#hire-us).

## What it makes

| You give | You get |
|---|---|
| one line ("15 s promo for my app") | a music-led film cut on the beat, with your real screens and logo |
| a product and its problem | a SaaS explainer or launch film, 15 to 90 s, words on screen or a voice |
| a photo of your pencil sketch | the same panels, moving |
| a topic, a script or a voice-over | a fact-checked, narrated explainer or documentary, timed to every word |
| raw talking-head footage | a creator edit: best takes, zooms, captions, cutaways, before and after |

9:16 for Reels, Shorts and TikTok, 16:9 for YouTube and websites, 1:1 for feeds. English, Urdu and Arabic script from right to left.

<img src="docs/results/barish.jpg" width="760" alt="Six frames of Barish, an AI motion graphics short: a rain warning on a phone, a yellow umbrella that opens, a photoreal wet lane with a walking woman, roofs from above, a chat bubble and the name">

"Barish", 12 s: 2D with one 3D shot of 2.3 s, because that is what a ten-year-old graphics card can carry. [Its spec](film/barish/spec.md). Barish is a made-up app; music "Laundry On The Wire" by HoliznaCC0 (CC0).

## How a film is made

1. **It looks at your computer** and answers 2D, 2D with one 3D shot, or 3D, with the minutes each would cost you.
2. **It asks once**, with guesses, so "yes" is a full answer.
3. **It writes the film down first**: person, pressure, turn, a world made for your subject, every size, colour, beat, curve and sound. `spec_check.py` refuses vague words.
4. **It fetches the real things**: your page cut into moving parts, true logos, the interfaces of well-known apps, CC0 surfaces, props, sounds and slow music with beat maps.
5. **It builds while you watch**, in Synthixx Studio: one clip per shot, one per sound. Move something by hand and it stays where you put it.
6. **It checks the speed**: new pictures and hits per second against 12 measured professional UI films, and names the seconds that drag.
7. **You say OK**, then the final file is rendered once, with true motion blur and sound at -14 LUFS.

### Synthixx Studio
Your AI edits a real timeline in your browser, with its own named cursor, and you can take over at any moment. The skill asks before it installs it (free, about 115 MB, runs only on your computer) and connects it to your AI through MCP.

```bash
python scripts/engine.py setup --for claude    # once; or codex, gemini, cursor
python scripts/engine.py open film/barish
python scripts/engine.py stop
```

No Studio wanted? `node film/render.mjs <film> --preview` plays any film live in the browser. More about the editor: [synthixx/synthixx-studio](https://github.com/synthixx/synthixx-studio).

## Why it does not look AI-made

Ask an agent for "a motion graphics video" and you usually get cards popping in a void, a wipe between every scene and one picture that stays too long. This skill measures those things:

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
| `rhythm_check.py --pace` | one picture that stays too long, too few hits (a note, never a block) | 12 professional UI films |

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

Node.js 18+, Python 3.10+, Git, FFmpeg and Chrome, on Windows, macOS or Linux. `python film/start.py doctor --fix` installs the small missing pieces. Blender (about 350 MB) only for 3D shots, only when you say yes.
No paid API key is needed.

## FAQ

**Is it free?** Yes, also for paid work, and the films are yours. The code itself is not free to take: see [License](#license).

**What does autonomous mean here?** You answer one message of questions. Motion Graphics Master then writes the film, fetches real screens, logos, music and sounds, animates, mixes, looks at its own frames and fixes what is weak. You watch, change what you like, and say OK before the final render.

**Which AI agents does it work with?** Claude Code, OpenAI Codex, Gemini CLI and Cursor: `SKILL.md` follows the open Agent Skills format. Films with Synthixx Studio were tested from Claude Code on Windows.

**How do I make a SaaS explainer or launch video with Claude Code?** Install the skill, paste the line above with your product in it, answer or accept the guesses, watch it being built, say what to change, render.

**Can it show my app, or apps like ChatGPT and Claude?** Your app comes from your page or your screenshots, cut into sharp moving parts. Well-known apps are drawn in their true proportions; you choose the words inside. Only for what they really do.

**Do I need to know motion design?** No. The agent makes the creative decisions and runs the checks; you watch and say what you feel.

**2D or 3D?** Your computer decides what is reasonable, you decide what you want. 2D needs no graphics card.

**Do I need a voice-over?** No. Words on screen and music work alone; a voice of yours or a synthetic one can lead the film.

**Is the output safe to publish?** Every sound, track, picture and surface is recorded with its licence and credit line. Other companies' logos stay theirs: show them only for what is true.

## Hire us

The skill is free and stays free. If you would rather have the film made for you, Synthixx does that:

- **Finish my film**: you started with the skill; we fix the idea, motion and sound.
- **Product film**: 15 to 20 s for a launch or a landing page, with your real screens and logo.
- **Reels from your footage**: talking clips cut, captioned and mixed.

Send one line; you get a plan and a price, and nothing is owed until you say yes. [Start here](https://www.synthixx.com/contact?from=skill)

## Author

Made and maintained by **Jawad Zaheer Kyani**, founder of Synthixx, Islamabad, Pakistan.
[Website](https://www.synthixx.com) · [Films](https://www.synthixx.com/projects/films) · [LinkedIn](https://www.linkedin.com/in/jawad-zaheer-kyani-455368411/)

## Gallery

<details>
<summary>Storymotion reels</summary>

Also in this repo: [`storymotion/`](storymotion/), a second skill for calm one-phrase-per-card voice reels.

| AI insaan | Attention |
|---|---|
| [![storymotion AI insaan reel](docs/results/storymotion-ai-insaan.jpg)](docs/results/storymotion-ai-insaan.mp4) | [![storymotion attention reel](docs/results/storymotion-attention.jpg)](docs/results/storymotion-attention.mp4) |

Click a poster to play.
</details>

## Repository layout

```
SKILL.md      the steps the agent follows
film/         the film engine: curves, camera, UI parts, app interfaces, renderer, 3D, sound, examples
references/   questions and spec, engine guide, SaaS films, worlds, motion, sound, taste
scripts/      Studio bridge, ideas, memory, logos, every check, the installer
assets/       open-licence fonts, UI sounds, a Remotion kit for the narrated pipeline
tests/        unit tests and render fixtures run in CI
```

Release history: [CHANGELOG.md](CHANGELOG.md).

## Contributing

Bug reports, ideas and films you made are welcome: open an issue. Changes sent as pull requests become part of the skill under its license.
If this skill saved you a weekend of keyframing, a ⭐ helps other people find it.

## License

[Synthixx Use License](LICENSE). Anyone may install and use the skill for free, also commercially, and owns the films made with it. Copying the code or texts into something else, sharing changed versions, or reselling it needs our written permission.
Versions up to v15.1.0 were published under MIT and stay so for those who have them.
Fonts: SIL Open Font License 1.1 (`assets/fonts/OFL.txt`). UI sounds: CC0 (Kenney). Third-party credits: [THIRD_PARTY.md](THIRD_PARTY.md).
