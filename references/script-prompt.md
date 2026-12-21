# Script + visuals prompt (offer it whenever the user asks for a video)

When the user only gives a topic, say this once, in their language, before writing anything:

> Two ways to go. **A (better result):** paste the prompt below into ChatGPT (or any strong chat model), let it write the
> script and the shot-by-shot visuals for your topic, then paste both answers back to me; I keep your words and build
> exactly those pictures. **B:** I do everything myself (script, visuals, voice, preview). Which one?

Never block on the answer: if the user says "you decide" or stays silent, take B. If they paste A, treat it as route 3
(`SKILL.md` → "+ visual prompt"): keep every word, one shot per note, `Source: user`.

## The prompt to copy (replace the three `<…>` fields)

```
You are a scriptwriter and a motion-graphics art director. Topic: <TOPIC>. Length: <SECONDS, e.g. 30> seconds,
<16:9 or 9:16>, audience: <WHO>. Language of the voice-over: <LANGUAGE>.

Part 1, SCRIPT. About 2.6 spoken words per second. A hook in the first sentence (a surprising fact, not a greeting).
One idea per sentence, at most 22 words per sentence, plain spoken words, numbers written the way they are said.
Only facts you are sure of; after the script list each fact with its source (a link or a book).

Part 2, VISUALS. A table with one row per sentence: the sentence number | what is on screen (one hero object, big, not
a collage) | the REAL asset it needs (photo, logo, screenshot: name the exact thing and where it can be downloaded
legally; never "a drawing of a real product") | the camera move (push in, pan, pull back, tilt) | the beat (the word on
which the picture lands). Each row must grow out of the previous one (same world, no cold cuts), and no two rows may
use the same move. Say light or dark background and why, and give 3 colours as hex.

Finish with: "Paste this whole answer back to the video agent."
```

## What to do with the paste
1. Split the script into `script.txt` (one sentence per line); run `script_check.py` and only report its notes.
2. Turn each visuals row into a storyboard scene (`Source: user`); list every real asset the rows name and ask before
   downloading any of them (name, source, size).
3. Show `storyboard.md`; build nothing until the user approves it.
