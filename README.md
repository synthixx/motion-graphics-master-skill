<div align="center">

# Motion Graphics Master: autonomous motion graphics skill for Claude Code, Codex, Gemini CLI and Cursor

A free, autonomous **master skill**: your AI agent makes SaaS explainer videos, app promos, product launch films and Reels, with sound, as a finished MP4.

<a href="docs/results/skill.mp4"><img src="docs/results/skill.webp" width="300" alt="Claude's chat box: three pencil sketches become three films, then the watch bursts and gym things fly out of the frame"></a>
<a href="docs/results/watch.mp4"><img src="docs/results/watch.webp" width="300" alt="A 3D watch in three rooms, orange, blue and pink; in each it bursts into the things of that life and folds together again"></a>

Two films made with this skill and Claude Opus 5.6. Watch with sound: [the skill, 24 s](docs/results/skill.mp4) · [the watch, 12 s](docs/results/watch.mp4).

### One line in. A finished film out, made in front of you.

It asks once, then plans, animates, adds the sound and checks the film by itself, in **Synthixx Studio**, the video editor your AI drives while you watch.
Music in the two films: "Back In The 80s" and "Sleep" by HoliznaCC0 (CC0).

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

Then say what you want, in your own words:

```text
Make a 15 s promo for my app Tally, a shared shopping list for flatmates.
```

You get one message of questions with the guesses filled in (2D or 3D, format, length, style, real screens, voice or text), a storyboard, a film that is built in front of you, and the file.

Made by [Jawad Zaheer Kyani](docs/FOUNDER.md), founder of [Synthixx](https://www.synthixx.com). Want the film without the work? [Synthixx makes it for you](#hire-us).

**On this page:** [What to say, what you get](#what-to-say-what-you-get) · [Install](#install) · [How it works](#how-it-works) · [Guides](#guides) · [Limits](#what-it-does-not-do) · [FAQ](#faq) · [Founder](#founder-jawad-zaheer-kyani-synthixx) · [License](#license)

## What to say, what you get

| You say | You get |
|---|---|
| "15 s promo for my app, here is the link" | a music-led film cut on the beat, with your real screens and logo |
| "explain my SaaS in 30 seconds" | a SaaS explainer video: one problem, one task, one result |
| "here is a photo of my pencil storyboard" | the same panels, moving |
| "make a documentary about this topic", or your script or voice-over | a fact-checked, narrated explainer, timed to every word |
| "edit this talking-head clip into a Reel" | zooms, captions, cutaways and sound, before and after if you want it |

9:16 for Reels, Shorts and TikTok, 16:9 for YouTube and websites, 1:1 for feeds. Product and SaaS films run 15 to 90 s.

### SaaS explainer video and product launch video
The skill asks who does what today, what goes wrong, the one act in your product that ends it, and what is different afterwards. Its timing comes from 22 real software films we measured: [what they do with their seconds](docs/guides/saas-explainer-video-with-ai.md).

### App promo video from your real screens
Your public page or your screenshot is cut into sharp, moving parts, so the film shows your interface and not a lookalike. It never signs in to your app: for pages behind a login you take the screenshot and cover private data. Well-known apps such as ChatGPT, Claude, Google and WhatsApp are drawn in their true proportions, with the words you choose, only for what they really do. [Step by step](docs/guides/product-launch-video-with-claude-code.md).

### Reels, Shorts and TikTok from talking-head footage
Give it a phone clip. It works from the transcript, puts the captions on the spoken words, and adds zooms, cutaways and sound. [Step by step](docs/guides/talking-head-video-to-reel.md).

### Documentary and explainer video from a topic, a script or a voice-over
Give a topic and it researches and writes the script. Bring your own words and they are not rewritten. Your voice or a local synthetic one leads, and every picture lands on its word.

### Kinetic typography, music and recorded sound
Words that roll, type, turn and write themselves, on the beat of real CC0 music, with a recorded sound on each contact.

### Urdu and Arabic motion graphics
Right-to-left text is supported in the film engine, with an Urdu phone keyboard. The built-in synthetic voice speaks English only; for Urdu or Arabic, bring your own recording.

<a href="docs/results/intro.mp4"><img src="docs/results/intro.webp" width="300" alt="A film made with Motion Graphics Master: a white ceramic timeline, a steel blade, a glass text field that says Cut the pauses, glass blocks that wait for a yes, and the Synthixx mark"></a>

The film about Synthixx Studio. [Watch with sound (MP4)](docs/results/intro.mp4). Music: "Laundry On The Wire" by HoliznaCC0 (CC0). Pottery clips: Mixkit.

<img src="docs/results/studio-v15-v16.jpg" width="760" alt="The same five sentences filmed twice. Above, version 15.8: headlines on top of flat coloured cards. Below, version 16: the words live on a ceramic timeline with steel and glass">

The same five sentences, with v15.8 above and v16 below. 15 s, drawn in Chrome on a graphics card from 2014 in about 8 minutes. [Its spec](film/studio-v16/spec.md) and [its storyboard](film/studio-v16/storyboard.png).

## Install

One command installs the skill for the agents you pick:

```bash
npx skills add synthixx/motion-graphics-master-skill
```

Choose the agents you use when it asks. Add `-g` to have it in every project. Update with `npx skills update`.

### Install in Claude Code

```bash
npx skills add synthixx/motion-graphics-master-skill -a claude-code -g
```

Start a new session and describe your video, or type `/motion-graphics-master`.

### Install in Codex

```bash
npx skills add synthixx/motion-graphics-master-skill -a codex -g
```

Then call it with `$motion-graphics-master`.

### Install in Gemini CLI

```bash
gemini skills install https://github.com/synthixx/motion-graphics-master-skill --scope user
```

Check it with `/skills list`. Use `--scope workspace` for one project only. Gemini may also pick up `storymotion`, the second skill in this repo (`legacy/storymotion/`); `gemini skills uninstall storymotion --scope user` removes it.

### Install in Cursor

```bash
npx skills add synthixx/motion-graphics-master-skill -a cursor -g
```

Type `/` in the Agent chat and choose the skill.

### All four at once, from a clone

```bash
git clone --depth 1 https://github.com/synthixx/motion-graphics-master-skill.git
cd motion-graphics-master-skill
python scripts/install_skill.py --agent all --scope user
```

On Windows use `py -3` instead of `python`. Add `--update` to replace an older install (a backup is kept in `skills-backup/`). Paths and manual setup: [platform compatibility](docs/PLATFORM_COMPATIBILITY.md).

### Requirements

Node.js 18+, Python 3.10+, Git, FFmpeg and Chrome, on Windows, macOS or Linux. `python film/start.py doctor --fix` installs the small missing pieces. Blender (about 350 MB) only for 3D shots, only when you say yes.
No paid API key is needed.

## How it works

1. **It looks at your computer** and answers 2D, 2D with one 3D shot, or 3D. With Blender installed it times a few real frames and says how many minutes 3D would cost you.
2. **It asks once**, with guesses, so "yes" is a full answer.
3. **It works in seven steps**: brief, story, script, shots, stills, motion with sound, finish. Each step is one short card with a form, an example and a check, so smaller models can follow it too. `spec_check.py` refuses vague words.
4. **You say yes three times**: to the story, to the storyboard, to three finished stills. The storyboard is drawn by the film itself. Changes are cheap there. A second agent looks at each one first. Say "do everything yourself" and it goes on alone.
5. **It fetches the real things**: your page cut into moving parts, true logos, the interfaces of well-known apps, CC0 surfaces, props, sounds and slow music with beat maps.
6. **It builds while you watch**, in Synthixx Studio: one clip per shot, one per sound. Move something by hand and it stays where you put it.
7. **It keeps the picture moving**, from the first frame to the last, and names the seconds that drag.
8. **You say OK**, then the final file is rendered once, with true motion blur and sound at -14 LUFS.
9. **You change your mind about one sentence**: say what, and only its seconds are rendered again.

### Synthixx Studio: the AI video editor with an MCP server
Your AI edits a real timeline in your browser, with its own named cursor, and you can take over at any moment. The skill asks before it installs it (free, about 115 MB, runs only on your computer) and connects it to your AI through MCP. Your agent runs these commands for you; to run them yourself, first go to the skill's folder (for Claude Code `~/.claude/skills/motion-graphics-master`).

```bash
python scripts/engine.py setup --for claude    # once; or codex, gemini, cursor
python scripts/engine.py open <film>
python scripts/engine.py stop
```

No Studio wanted? `node film/render.mjs <film> --preview` plays any film live in the browser. More about the editor: [synthixx/synthixx-studio](https://github.com/synthixx/synthixx-studio).

## Why it does not look AI-made

Ask an agent for "a motion graphics video" and you usually get cards popping in a void, a wipe between every scene and one picture that stays too long. This skill measures those things, remembers your last films and picks a different style world for the next one:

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

## Continue development with another AI agent

The full project plan, architecture notes, task roadmap, decision log and strict Claude Code continuation prompt are maintained in [`docs/MASTER_PLAN.md`](docs/MASTER_PLAN.md) and [`docs/continuation/`](docs/continuation/). Any model continuing development should start with [`AGENTS.md`](AGENTS.md) and [`AI_HANDOFF.md`](docs/continuation/AI_HANDOFF.md). This keeps the project context and engineering rules in GitHub rather than in a single chat.

## Guides

- [How to make motion graphics with Claude Code, step by step](docs/guides/motion-graphics-with-claude-code.md)
- [How to make a product launch or app promo video with Claude Code](docs/guides/product-launch-video-with-claude-code.md)
- [SaaS explainer video with AI: what 22 real films do with their seconds](docs/guides/saas-explainer-video-with-ai.md)
- [Edit a talking-head video into a Reel with Claude Code](docs/guides/talking-head-video-to-reel.md)

## What it does not do

- **No photoreal text-to-video.** It animates with code, real screens, photos and 3D. It does not invent filmed people or places like a video model.
- **It needs a shell.** A chat app that cannot run commands and open files cannot make the film.
- **3D is slow.** 8 s of one simple 3D object took about 25 minutes on a GTX 970 graphics card; a whole street takes about five times as long. 2D needs no graphics card.
- **Tested mostly in one place.** Films in the Studio were made from Claude Code on Windows 10. For Codex, Gemini CLI and Cursor we check the skill format and the install folders, but we have not yet run the skill live in them. Our automatic checks run on Linux; macOS has not been tried.
- **It is not one click.** It waits for your OK on the story, the shots, the stills and the finished film, unless you tell it to do everything itself.
- **Version 16 is new.** One 15 s film was made with it from start to end, by one strong model that worked alone; its judge was the same model without the maker's notes. Small models, long films and a blind comparison have not been tried.
- **There are no finished style packs.** The twelve styles are descriptions; every film builds its own design, which takes longer than a template.
- **The new 3D stage needs Chrome 157 or newer** for full speed, and a computer with some kind of graphics card. A whole film of it is about 1 s of work for each frame here.

## FAQ

### Can Claude Code make videos?
Yes, as animation written in code and rendered to an MP4 on your computer. Motion Graphics Master gives Claude Code the plan, the film engine, the sound and the checks for that. It does not film photoreal scenes.

### How do I make motion graphics with Claude Code?
Install the skill, say in one line what the film is for, answer or accept the guesses, watch it being built, say what to change, then render. The [step-by-step guide](docs/guides/motion-graphics-with-claude-code.md) shows each step.

### Can Codex make motion graphics?
The same skill installs in OpenAI Codex and is called with `$motion-graphics-master`. We have checked the format and the install folder, not a live run in Codex; our own films so far were made in Claude Code.

### Does it work with Gemini CLI and Cursor?
It is made for both: `SKILL.md` follows the open Agent Skills format, and both read it from their skills folder. We have not run it live in either yet. If something does not work in your agent, open an issue.

### What is a master skill?
It is our name for one skill that covers a whole job instead of one step of it; Claude Code and Codex have no official type called that. This one covers motion graphics: story, design, animation, camera, interfaces, 3D, sound, editing and checking. It loads only the part your film needs.

### What does autonomous mean here?
You answer one message of questions. The skill then writes the film, fetches real screens, logos, music and sounds, animates, mixes, looks at its own frames and fixes what is weak. You watch, change what you like, and say OK before the final render.

### Is it free? Is it open source?
Free, also for paid work, and the films are yours. It is not open source: the code may be used, not copied into something else or resold. See [License](#license).

### Do I need After Effects or Premiere Pro?
No. The film is drawn, animated and mixed by the skill's own engine.

### Do I need an API key?
Not for the skill. Your AI agent has its own plan and usage limits.

### Can it add a voice-over, music and sound effects?
Yes. Words on screen and music are enough for many films. A voice can be your own recording in any language, or a local synthetic one in English, which is a separate free install. Every sound and track is recorded with its licence and credit line.

### Is the film safe to publish?
Every sound, track, picture and surface is listed with its licence. Other companies' logos stay theirs: show them only for what is true.

### How long does it take to make a video?
It depends on the film, the agent and the computer. If you want 3D, the skill times a few frames on your computer first and tells you the minutes.

### Do I need to know motion design?
No. The agent makes the creative decisions and runs the checks; you watch and say what you feel.

### Is it built on Remotion or HyperFrames?
Product films use the skill's own film engine and need neither. Talking-head edits use Remotion, and long narrated films may use it too. Remotion has its own licence for companies.

## Hire us

The skill is free and stays free. If you would rather have the film made for you, Synthixx does that:

- **Finish my film**: you started with the skill; we fix the idea, motion and sound.
- **Product film**: 15 to 20 s for a launch or a landing page, with your real screens and logo.
- **Reels from your footage**: talking clips cut, captioned and mixed.

Send one line; you get a plan and a price, and nothing is owed until you say yes. [Start here](https://www.synthixx.com/contact?from=skill)

## Founder: Jawad Zaheer Kyani, Synthixx

<a href="docs/FOUNDER.md"><img src="docs/brand/jawad-zaheer-kyani.jpg" width="150" align="left" alt="Jawad Zaheer Kyani, CEO and Founder of Synthixx, maker of Motion Graphics Master"></a>

**Jawad Zaheer Kyani** is the CEO and Founder of Synthixx (Synthixx Technologies Private Limited), Islamabad, Pakistan. He made Motion Graphics Master and Synthixx Studio.

He builds software, AI agents, websites and films, and wrote this skill from the way he makes his own. *"AI writes the first draft. I make the last decision."*

[Full profile](docs/FOUNDER.md) · [Website](https://www.synthixx.com/founder) · [Films](https://www.synthixx.com/projects/films) · [LinkedIn](https://www.linkedin.com/in/jawad-zaheer-kyani-455368411/) · [GitHub](https://github.com/synthixx)

<br clear="left">

## Gallery

<details>
<summary>Storymotion reels</summary>

Also in this repo: [`legacy/storymotion/`](legacy/storymotion/), a second skill for calm one-phrase-per-card voice reels. `npx skills add` does not install it: copy the folder to `.claude/skills/storymotion/`.

| AI insaan | Attention |
|---|---|
| [![storymotion AI insaan reel](docs/results/storymotion-ai-insaan.jpg)](docs/results/storymotion-ai-insaan.mp4) | [![storymotion attention reel](docs/results/storymotion-attention.jpg)](docs/results/storymotion-attention.mp4) |

Click a poster to play.
</details>

## Repository layout

```
SKILL.md      the steps the agent follows
film/         the film engine: curves, camera, live interface on a 3D stage, app interfaces, storyboard, renderer, sound, examples
references/   the cards of the seven steps, engine guide, motion craft, SaaS films, styles, sound, taste
scripts/      Studio bridge, ideas, memory, logos, every check, the installer
assets/       open-licence fonts, UI sounds, a Remotion kit for the narrated pipeline
legacy/       the pipeline from before v15 and a second skill, kept for older projects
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
