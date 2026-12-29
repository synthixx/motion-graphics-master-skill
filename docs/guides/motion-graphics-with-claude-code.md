# How to make motion graphics with Claude Code, step by step

Claude Code can make motion graphics because an animation can be written as code and rendered to an MP4 on your computer. What it lacks out of the box is a plan, a sense of timing, real sounds and a way to check its own frames. A skill gives it those. This guide uses Motion Graphics Master, which is free to use.

**In short:** install the skill, say in one line what the film is for, answer one message of questions, look at the sketch, watch it being built, say what to change, render.

## What Claude can and cannot do here

| It can | It cannot |
|---|---|
| animate words, shapes, interfaces, photos, maps, charts and 3D objects | film real people or places that nobody photographed |
| use your real page, screenshots, logo and voice | sign in to your app for you |
| choose music, put recorded sounds on each contact and mix them | hear the mix; it measures loudness and timing |
| look at its own frames and fix them | know your taste before you say it |

## 1. Install

You need Node.js 18+, Python 3.10+, Git, FFmpeg and Chrome.

```bash
npx skills add synthixx/motion-graphics-master-skill -a claude-code -g
```

Start a new Claude Code session. Then ask it to check the computer:

```text
Use motion-graphics-master and check that my computer has everything for a film.
```

It runs `film/start.py doctor --fix`, which installs small missing pieces, and `film/start.py machine`, which says how much 3D your computer can carry. It times a few real frames if Blender is installed; without Blender it plans the film in 2D. On our GTX 970, a graphics card from 2014, the answer was: *2D film with one 3D shot of 2 to 3 seconds; 2.5 s of 3D takes 7 to 34 minutes.* 2D needs no graphics card.

## 2. Say one line

A good first line has a product, a person and a length:

```text
Make a 15 s promo for my app Tally, a shared shopping list for flatmates.
```

You do not need words like "premium", "smooth" or "cinematic". They leave every decision open, and open decisions are what makes AI videos look alike.

## 3. Answer once

One message comes back with a guess after every question, so "yes" is a full answer:

- Who is it for, and what goes wrong for them today?
- 2D, 3D or a mix?
- Where will it run, and how long?
- Which of three looks, or a video you like?
- Which real things may it use: link, screenshots, logo, one true number?
- Voice or words on screen, and in which language?
- How should it feel, and what should people do at the end?

The first question matters most. "Two flatmates buy the same milk" makes a film. "A smart list app" does not.

## 4. Look at the story before the pictures

You get the story in one line, a rough sketch page and one short line per shot. Change things now: a sentence costs nothing, a finished shot does.

Behind it the skill writes a spec with sizes, colours, beats, curves and sounds. Here is a real one: [Synthixx Studio, 15 seconds](../../film/studio-v16/spec.md).

## 5. Watch it being built

With Synthixx Studio (free, about 115 MB, runs on your computer) the film opens in an editor in your browser. Each shot is a clip, each sound is a clip, and what you move by hand stays where you put it. Without the Studio there is a live preview: ask for "the live preview". To open it yourself, go to the skill's folder (`~/.claude/skills/motion-graphics-master`) and run:

```bash
node film/render.mjs "path/to/your film" --preview
```

## 6. Say what is wrong, with the second

- "At 0:04 the card is too small to read."
- "The middle drags."
- "The sound at 0:07 comes too late."

This works better than "make it better". The skill also measures the pace and names the seconds where one picture stays too long.

## 7. Render once

When you say OK, the final file is made once, with real motion blur and sound at −14 LUFS. After that the skill checks the MP4 itself for freezes, loudness and an empty first frame.

## What usually goes wrong

| You see | Say |
|---|---|
| cards floating in an empty space | "Fill the frame: the main thing 45 to 90 % of the width." |
| your app looks invented | "Use my real page", with the link or a screenshot |
| it feels slow | "More pictures in the seconds you marked as slow." |
| too many words | "A hook of up to five words, the name, one line." |

## Remotion, HyperFrames or this?

Remotion renders React components to video and HyperFrames renders HTML to video. Both are tools for building a film. Motion Graphics Master is about directing one: story, timing, sound and checks. Its product films use their own engine; talking-head edits use Remotion, and long narrated films may use it too. Remotion has its own licence for companies.

Next: [product launch and app promo videos](product-launch-video-with-claude-code.md) · [SaaS explainer videos](saas-explainer-video-with-ai.md) · [talking head to Reel](talking-head-video-to-reel.md)

---

Written by [Jawad Zaheer Kyani](../FOUNDER.md), founder of [Synthixx](https://www.synthixx.com), December 2026. Part of [Motion Graphics Master](../../README.md), the autonomous motion graphics skill for Claude Code, Codex, Gemini CLI and Cursor.
