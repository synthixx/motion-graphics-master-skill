# Script contract for `gallery-spotlight` (write the script FOR the template)

- Shape: 8-9 lines, <= 14 words per line. One sentence = one line = one card = ONE exhibit (a single physical object you can put on a plinth). Every line has exactly ONE key (2 words max, engraved caps) and ONE drawable object.
- Energy `calm`: no exclamations, no hype words; facts, dates, a quiet turn. Numbers are welcome (they become the ghost numeral behind the object).
- First line <= 9 words and names the topic; no "Hi / welcome / today". Fact-check every claim (`sources.md`). Nothing the audience cannot SEE.
- Last line is NOT a like / share / follow CTA: it completes the first line so the film loops (owner rule 2026-12-13); one in-video question at ~65 % so viewers comment a guess.
- Every object needs a museum name for its placard (short, 2-4 words, e.g. "SEALED ENVELOPE", "MAINFRAME COMPUTER"); write the list `No. 01 ... No. 0N` in `plan.md`.
- Voice: `uv run engine/tts.py --file script.txt -o audio/vo_raw.wav --voice am_liam --speed 1.0 --max-pause 0.35`, then loudnorm -13.5 (never EQ / compress the voice). Leave a clear beat (~0.4 s) between sentences: the lights dim there.
- Look-specific: invention / history stories, object and product stories, brand origins.
