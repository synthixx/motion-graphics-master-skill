# Script master: topic → a natural, showable voice-over script

Only when the user gave a topic. A given script is never rewritten (run `script_check.py` and report its notes).
The script decides the video: a line that can't be pictured, or that no person would say out loud, can't be saved by
motion graphics. Gate: `python S/scripts/script_check.py script.txt [--lang en|hi] [--target 35]` = PASS.

## 1. Research (before writing a word)
- Find the ONE surprising true thing (the hook) and the story around it: who, when, where, what changed, why it matters now.
- 2 independent sources per name, date and number → `research.md` (`claim | source 1 | source 2`). Disagreement →
  safe wording ("about", "billions") and a note. Never invent a number, a quote or a name. A disputed quote is told
  as a story ("The story goes that she said…").
- Collect 5–10 **concrete details** (an object, a place, a sound, a colour, a time of day): they become the pictures.

## 2. Shape
| Length | Lines | Shape |
|---|---|---|
| Short 25–45 s | 7–12 | hook → setup (who/where) → the problem or mystery → turn ("But…") → payoff → today/why it matters → CTA |
| 60–90 s | 14–22 | the same, with one complication before the payoff |
| long-form | sequences of 20–60 s | each sequence has its own small hook and turn |
Words per second when spoken: ~3.0 (English TTS, measured), ~2.8 (Hindi/Urdu). `--target` checks the total.

## 3. Hook (line 1, ≤ 14 words, no greeting, no "In this video")
Pick the pattern the facts support; write two, keep the stronger:
| Pattern | Example |
|---|---|
| the surprising fact, stated flat | The first X-ray of a human body was a woman's hand, still wearing her ring. |
| the contrast | He sold ten percent of Apple for eight hundred dollars. |
| the result first, then rewind | This photo made a doctor cry in 1896. Here's why. |
| the stakes | One typo in this line cost NASA eighteen million dollars. |
| the specific number | Four hundred and twenty six days. That's how long the Voyager signal takes… |
| the question whose answer is a picture | Why does every map you've seen lie about Africa? |
Never: "Have you ever wondered…", "Did you know…" as a crutch, "Let's dive in", "In today's world".

## 4. How people actually talk (the natural pass)
- One idea per line, ≤ 22 words; mix short punches (3–6 words) with medium lines. Three long lines in a row is a lecture.
- Concrete over abstract: "a glass tube in a dark lab" beats "a scientific apparatus". Verbs that move: sold, broke, lit up.
- Plain words a 12-year-old knows; one technical word per line at most, explained by the picture.
- Time words carry the story: "Then", "Still,", "Within months,", "Twelve days later".
- Numbers as they are spoken ("eighteen ninety-five", "ten percent"); max one number per line, two only as a comparison.
- Let the picture do half the work: don't describe what the viewer will see ("as you can see", "here we have").
- Banned AI phrasing (script_check fails on it): delve, tapestry, testament to, in today's (fast-paced) world,
  unlock, unleash, game-changer, revolutionize, "Not just X, it's Y", "Imagine a world", "Let's dive in",
  "buckle up", "the rest is history", "little did he know", "changed everything forever".
- End on a line that lands softly: a fact that reframes the hook, then the CTA (the channel's own words).

## 4b. Explainers and long-form (how/why topics, anything over ~60 s)
- **One spine**: the whole script answers one question or follows one journey. Test: if two sections could swap
  places without anyone noticing, it is a glossary; find the question that orders them.
- **Why before how**: for each idea, what breaks without it → how it works → what that buys. Cut mechanism detail
  before you cut a "why" line.
- **One running example** carried through the whole video (one user, one order, one photo), so every section shows
  the same thing changing. It is the script-side twin of the plan's one world and hero.
- **Numbers become a scale people feel** ("enough paper to reach the Moon", "one in every four phones"), or they go.
- **One analogy, kept** while it still predicts correctly, and dropped when it stops; never one per section.
- **Idea first, name second**: explain it plainly, then "…this is called X"; a name that is never used again didn't need to be said.
- **Seams carry weight**: a section ends on the question or cost the next one answers, and the next opens by naming
  what was just achieved. Never "Next, let's look at…" (script_check fails it).
- **The narrator may judge** ("this is the part that matters", "that sounds obvious. It isn't."), and says "roughly"
  where a number is rough.

## 5. Showable test (every line)
Ask "what is the picture, and on which word does it change?" Write the answer next to the line in `research.md`.
No answer in one phrase → rewrite the line (more concrete) or merge it. These answers seed the visual plan.

## 6. Read-aloud pass (last)
Read every line at speaking speed. Rewrite anything you stumble on, anything with two commas in a row, and any
sentence that only works on paper. Then `script_check.py`. Non-English TTS: a display file (what's on screen) and a
TTS file with the **same word count per line** (`script_check.py --tts tts.txt` compares them).

## 7. Hand-off to the voice model (TTS is another model's job; the text you give it is ours)
- Deliver `script.txt` (one sentence per line) plus a paste-ready block for the user's TTS: numbers, units, acronyms
  and URLs written as spoken ("twenty-four seven", "A-I", "dot com"); pauses by punctuation (`…` hesitation, `—` short
  beat, an empty line between sections); no emoji, hashtags, markdown or stage directions inside the block.
- Expressive models with emotion tags (e.g. ElevenLabs v3: `[curious]`, `[warmly]`): at most one tag per 1–2 lines,
  only where the mood turns (the plan's `Arc`). Models without tags read tags aloud: leave them out.
- Odd names: give a sound-alike spelling ("Röntgen" → "RENT-gen") or ask the user to add it to the model's pronunciation list.
- Give a second hook (variant B) for the user to pick.
- **When the audio comes back**: `python S/scripts/sync_check.py vo script.txt words.json` diffs what was said against
  the script (missing, extra or changed words). Fix the words.json spelling or ask for that one line again
  (`splice_line.py`) before planning: every cue is keyed to these words.

## Before → after (why)
| Before | After | Why |
|---|---|---|
| X-rays are a revolutionary technology that changed medicine forever. | Within months, doctors around the world were using X-rays to find bullets. | concrete, a picture (a bullet on film), a time word, no "forever" |
| In 1895, Wilhelm Röntgen, a German physicist, discovered a mysterious form of radiation. | In November eighteen ninety-five, a German physicist was experimenting with a glass tube in a dark lab. | spoken numbers, a place you can see, the mystery saved for the next line |
| Let's dive into the incredible story of Apple's forgotten founder. | One man sold ten percent of Apple for eight hundred dollars. | the hook IS the story; no throat-clearing |
