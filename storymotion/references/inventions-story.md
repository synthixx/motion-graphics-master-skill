# Invention story mode (Inventions channel): script first, STOP, asset-sheet prompt, then the whole video
Owner 2026-12-11: "script likh kr ruk jao, mujhe image prompt do; jab main image du tab AI puri video bana de". Use for every row of
`channels/inventions/SERIES_30_SHORTS.md`. Reference build: `rm/2026-12-inventions-elevator-brake` (Otis brake, 35 s, 9 cards).

## Phase 1 (before the owner does anything): research + script + card table + prompt, then STOP
1. **Pick** the invention (owner's name, or the next un-built row of the series list). Read only `channels/inventions/STRATEGY.md`.
2. **Facts:** 2 sources (WebSearch/WebFetch; Wikipedia + a museum / patent / biography page). Save `projects/<slug>/sources.md` (claim → source).
   A claim only one source or a legend carries is told as "the story goes that ...". No number or quote without a source.
3. **Script** (English, ~80 words, 30-36 s at 2.4 w/s with Kokoro af_nicole speed 1.05; 12-60 s allowed): one fact per sentence, ≤ 12 words each, numbers as words ("eighteen fifty-four").
   | # | job | example (Otis) |
   |---|---|---|
   | 1 | hook with a year/number | In 1854, a man stood on a platform high above a crowd. |
   | 2 | the dare / problem | Then he ordered his own rope to be cut. |
   | 3 | the moment | The platform dropped a few inches, and stopped. |
   | 4 | the legend line ("the story goes") | The story goes that he said, all safe, gentlemen. |
   | 5 | who/what made it work | Elisha Otis had built a spring brake that grips the rails ... |
   | 6 | before | Before that, nobody trusted elevators. |
   | 7 | after | After it, buildings could finally grow upwards. |
   | 8 | punch line tying to today | Every skyscraper you have ever seen started with one cut rope. |
   | 9 | CTA | Follow for the next invention story. |
   Every sentence must be drawable as ONE hero + ONE KEY word (the key is the word you can type huge: a number, a verb, an object).
4. **Card table**: one row per sentence: setup line · KEY · hero · direction of entry (conveyor: alternate right/left) · corner star yes/no (4 of 9). Heroes may repeat ≤ 2x.
5. **Asset-sheet prompt** (references/asset-sheet.md template): exactly the heroes the table needs (6-8), listed left to right, top to bottom:
   the main person (a FICTIONAL period-correct figure, never a real likeness), the key object/invention (3/4 view), the problem object, the reaction crowd
   (waist-up, wide gutters), the "after" object (modern result), and ALWAYS a polished chrome four-point star last. Premium wording: `cinematic hyper-detailed 3D render, <era materials: antique brass, dark iron, aged wood...>,
   warm copper-orange accent, dramatic soft rim light, sharp crisp edges, photoreal micro-detail`, flat #E8E8E8 background, 4096 px, very wide gutters, no text.
6. **Deliver to the owner in chat:** the script (English), the card table, the prompt in a code block. **Then STOP.** While waiting, start the voice in the background
   (`uv run engine/tts.py --file projects/<slug>/script.txt -o projects/<slug>/audio/vo_raw.wav --voice af_nicole --speed 1.05 --max-pause 0.4`, then
   `ffmpeg -af loudnorm=I=-12.5:TP=-1.2:LRA=7 -ar 44100 -ac 1`) and scaffold the project (`new_story.py`, copy the latest `sm.tsx`/`sm2.tsx`/fonts/sfx).
   Check ≥ 2.2 and ≤ 2.8 words/s and 30-38 s; redo the voice with another speed otherwise.

## Phase 2 (when the sheet arrives): build everything without asking
1. Get the file. If the pasted image is not on disk (no new file in the session's images folder), ask ONCE: "save it as projects/<slug>/sheet/sheet.png" and wait.
2. Cut: `python scripts/split_sheet.py sheet.png sheet/cut --names a,b,c --key --holes <items with openings: frames, platforms, rings>`; LOOK at index.jpg (merged items → crop by hand, wide gutters next time). Upscale x2.4 (LANCZOS) into `public/img`.
3. Build `src/Film.tsx` from the Otis build: calm dissolves (`Shot push={0}`), text static, typed keys, hero entry alternating right/left, whoosh 18 f before each change (v 0.22), crowd/torso crops anchored below the frame bottom, `Mist` under grounded objects,
   chrome stars with centre ON a frame corner (size 520-560) on 4 of 9 cards.
4. Check: stills of every card (describe each in a sentence), QA render at 0.5 → `smooth_check` PASS, `mix_check` PASS; `bar_check` vs a calm reference is informational.
5. Studio on a free port (terminal tab + preview), update `SERIES_30_SHORTS.md` row, write `publish.md` (title, description with the sources, 5 hashtags). No final render: the owner renders.
6. Report in Roman Urdu: what was built, numbers, what is soft (sheet resolution), what he must do.
