# Edit a talking-head video into a Reel with Claude Code

You have a phone clip of someone talking and want a Reel, Short or TikTok with captions, zooms and cutaways. Claude Code can do that edit when it works from the transcript, because then it knows which word is spoken on which frame.

**In short:** give it one clean clip, let it write down the words with their times, keep one story of 12 to 40 seconds, put one treatment on each line, check every cut by ear.

## Which footage works

- One person, a clear voice, a face that is not at the edge of the frame.
- Your own clip, or a client's clip with their OK. Never another creator's video.
- A good single take needs no cutting: the speaker plays on, and the edit happens on top.
- A clip with retakes or long pauses is cut down first.

## The line to paste

```text
Use motion-graphics-master. Edit this clip into a 30 s Reel, 9:16: <path to the file>.
Keep my voice. Captions inside the frame, zoom on the important words,
cutaways where I name a thing, quiet music. Names spelled: <names>.
```

Give it the names. Speech recognition gets names wrong more than anything else.

## What happens

1. **Transcript.** Every word gets its time, on your computer.
2. **One story.** The strongest line opens, two to four lines support it, one line closes. If the clip is already good, this step is skipped.
3. **One treatment per line**, chosen by what the line says:

| The line says | The edit does |
|---|---|
| a claim | one big word and a quick zoom |
| a number, a time, a price | a counter or a card, with the speaker moved aside |
| a name or a role | a name card beside the face, never over it |
| a list | small labels, one for each spoken word |
| how something works | a cutaway: a phone, a screen, a simple diagram |
| "you" | a close-up on the face |

4. **Captions** appear on the frame where the word is spoken and leave with the line.
5. **Sound.** The voice leads, the music lies 8 to 12 dB under it, and the whole file is set to −14 LUFS.

## Numbers from edited Reels

We measured seven successful before-and-after Reels published by video editors: 15 to 49 seconds long (middle value 33), 3.1 to 4.1 words a second after the edit, pauses only 1 to 5 % of the time, and a cut, zoom or cutaway about every 2 seconds. Seven is a small number, so take it as a starting point.

## Check before you post

- Listen to every cut once. A clipped breath is louder than you think.
- Is every name spelled correctly in the captions?
- Does any text cover the eyes or the mouth?
- Is all text above the buttons of the app, roughly the lowest 300 of 1920 pixels?
- Watch it once without sound.

## What it does not do well

It cannot save bad sound, it does not invent footage you did not film, and putting graphics *behind* a person needs a clean cut-out of them. From a very long recording it picks the best answer first, so say which topic you want if you have one in mind.

This work runs through the skill's Remotion pipeline. Remotion is free for individuals and small teams; companies should read [its licence](https://www.remotion.dev/license).

Next: [step-by-step basics](motion-graphics-with-claude-code.md) · [product launch videos](product-launch-video-with-claude-code.md)

---

Written by [Jawad Zaheer Kyani](../FOUNDER.md), founder of [Synthixx](https://www.synthixx.com), December 2026. Part of [Motion Graphics Master](../../README.md), the autonomous motion graphics skill for Claude Code, Codex, Gemini CLI and Cursor.
