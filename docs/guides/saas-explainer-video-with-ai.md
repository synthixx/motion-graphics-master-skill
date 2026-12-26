# SaaS explainer video with AI: what 22 real films do with their seconds

Most advice on SaaS explainer videos is a feeling. We watched 22 public films by software companies and studios (2018 to 2026, 19 to 95 seconds long) frame by frame and wrote down when things happen. One person measured them, and they were chosen by hand, so read the numbers as "usual", not as rules.

**In short:** the hook is over in 3.4 to 5.5 seconds, a real screen appears within 1 to 6.5 seconds, proof takes 40 to 60 % of the film, and one picture stays 2.1 to 2.6 seconds in short films.

## The numbers

| Part | Usual (middle half of the films) |
|---|---|
| Hook | 3.4 to 5.5 s |
| Pain, when there is one (9 of 22 films) | 4.5 to 13.5 s, 10 to 19 % of the film |
| First real screen | after 1 to 6.5 s |
| Product name, first time | about 5 s |
| Proof: the act and its result | 40 to 60 % of the film |
| End: line, logo, address | 3 to 5.5 s in a short film, about 10 % |
| One picture stays | 2.1 to 2.6 s in short films, 2.8 to 5 s in long ones |
| Voice | 2.7 to 3.5 words a second while talking, about 2.2 over the whole film |

## Which film do you need?

| Kind | When | Length |
|---|---|---|
| One task, start to finish | people do not know the tool yet, or a new feature | 15 to 45 s |
| Pain, turn, product | the problem is felt but has no name | 25 to 60 s |
| Launch | the name is already known | 20 to 40 s |
| Several features | people already use it | 45 to 70 s, one chapter each |
| Presenter and screen | trust in a person, vertical ads | 25 to 70 s |

If you are not sure, take the first one.

## How good films show an interface

1. They start on one control, 60 to 90 % of the frame wide, and not on the whole window.
2. The whole window appears once or twice for 1 to 3 seconds, as proof that the product is real.
3. They remove what does not matter: menus, sidebars, empty columns.
4. They follow ask, think, result. The short beat of thinking makes software feel alive.
5. One thing travels through the film: the same request becomes a list, then a chart, then a message on a phone.
6. Words that must be read are at least 4 % of the frame height.

## What went wrong in finished films

| Seen | Better |
|---|---|
| whole windows for 20 seconds, with text nobody can read | the one row that matters |
| labels such as "Smart Control" over a dashboard | the act, and what the person gets |
| the logo for the first 3 seconds | the problem or the control |
| 7 to 8 seconds in which nothing moves | a new state every beat |
| a beautiful film, and nobody can say what the product does | show it to one person and ask |

## Make one with an AI agent

Install [Motion Graphics Master](../../README.md#install) in Claude Code, Codex, Gemini CLI or Cursor. It reads these numbers before it asks you anything. Then:

```text
Use motion-graphics-master. Make a 30 s explainer, 16:9, for my SaaS <name>: <page link>.
<Who> does <what> today. What goes wrong: <one real example>.
Show one task from start to finish on my real screens.
```

It asks once with guesses, shows a sketch, builds the film while you watch, and `rhythm_check.py --pace` names the seconds that drag. You decide when it is finished.

The full working notes, including how to film an interface: [references/saas-video.md](../../references/saas-video.md).

Next: [product launch and app promo videos](product-launch-video-with-claude-code.md) · [step-by-step basics](motion-graphics-with-claude-code.md)

---

Written by [Jawad Zaheer Kyani](../FOUNDER.md), founder of [Synthixx](https://www.synthixx.com), December 2026. Part of [Motion Graphics Master](../../README.md), the autonomous motion graphics skill for Claude Code, Codex, Gemini CLI and Cursor.
