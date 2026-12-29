# Script contract for `editorial-cream` (write the script FOR the template, not the other way round)
A weak model can follow this table; `build.example.jsx` is the proof of how each row becomes a scene.

## Shape (30 s, 98 words, 8 cards = 8 lines in script.txt, one sentence per line, Kokoro am_liam 1.0 ~ 3.2 w/s)
| card | job | words | KEY (huge, orange) | HERO (drawable) | MOTION (second moving thing) |
|---|---|---|---|---|---|
| 0 hook | name the topic + the twist in one line, <= 9 words | 8-9 | the topic noun ("virus") | the object itself | transform box snaps, object slides aside, subject peeks |
| 1 who/when | person + year + place | 14-20 | the person's name | likeness portrait (owner photo) | year stamp, slide-aside, node/timeline strip |
| 2 what | the action | 8-10 | the verb phrase ("all by itself") | 3 objects in a row | hop along an arc line |
| 3 proof | the exact words/number on screen | 12-18 | (the quote itself, mono) | device + terminal | scan sweep, crawling object |
| 4 turn | what it did NOT do (3 beats) | 10-12 | "nothing." x2 + "experiment." | one spinning object | check marks, flat line |
| 5 answer | the counter-move + name | 12-15 | the name ("Reaper") | big tool | swing + slash + speed lines |
| 6 twist | both sides came from one place | 10-12 | "antivirus" / "same lab." | the two opposed objects | brackets, link line, chip |
| 7 CTA | "Like, share, and follow for the next first invention." | 9 | "first invention." | the shield + 3 popup cards | popup deck deals in |

## Hard rules (script_check)
1. One sentence = one line = one card. Every line has exactly ONE key (a word you can type 130-190 px) and ONE drawable hero.
2. First line <= 9 words and names the topic; second line gives who/year/where. No "Hi / welcome / today".
3. Fact check every claim against a source (write `sources.md`); if a fact is contested, drop it or say "the story goes".
4. Nothing the audience cannot SEE: abstract sentences ("it changed the world") are banned; replace by an object or number.
5. Last line is the CTA, identical on every film of the series.
6. 90-110 words total; no sentence over 20 words; every number written as digits.
Voice: `uv run engine/tts.py --file script.txt -o audio/vo_raw.wav --voice am_liam --speed 1.0 --max-pause 0.35` then
`ffmpeg -af loudnorm=I=-13.5:TP=-1.2:LRA=7 -ar 44100 -ac 1 audio/vo.wav`. Never EQ / compress / gate the voice without the owner's OK.
