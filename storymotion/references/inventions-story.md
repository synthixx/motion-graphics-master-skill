# Invention story mode (Inventions channel): script first, STOP, asset-sheet prompt, then the whole video
> **Update 2026-12-13 (owner, overrides the details below where they differ):** deliver TWO prompts per topic, the asset sheet (isolated objects, flat green #00B140, <= 9, sized to the generator) and the likeness prompt (his photo), never a designed scene; EffectCraft + template `editorial-cream` is the build path (`templates/editorial-cream/`, `kit/`); voice Kokoro am_liam 1.0 (loudnorm -13.5); no like/share/follow ending (hard loop + one in-video question instead); no sparkle-star rule. See `asset-sheet.md`, `design-research.md`.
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

## "First X" series rules (owner 2026-12-11, from The First Wheel; do not repeat these mistakes)
- **Deliver together in the first message:** script, card table, asset-sheet prompt, AND `publish.md` (YouTube title + 2 alt titles + description with sources + AI disclosure, Instagram/TikTok caption, Instagram caption for the Promo that ends "Comment SKILL"). Never wait to be asked.
- **Every script ends:** "Like, share, and follow for the next first invention." Voice: `af_bella` speed 0.76 (Adam rejected), ~2.4-2.6 words/s.
- **Two compositions per topic:** `Main` (full frame, owner uploads) + `Promo` (copy `rm/2026-12-inventions-first-wheel/src/Promo.tsx`: storyboard thumbs left, real video right, tagline, editor timeline with `public/audio/env.json` waveform and `public/sb/s1-9.jpg` thumbs from QA stills).
- **Smooth (motion-graphics-master smooth_check mindset):** hero idle must be tiny (sway 0.5 deg, drift 2 px, bob half, no arrival rotation: local `sm.tsx` Cut), cards drift in only 2 % (`<Shot dist={0.02} inF={40} outF={16} push={0}>`), one frame jump = fail. Run `smooth_check.py` and `mix_check.py` on a 0.5 QA render BEFORE showing Studio.
- **SFX:** whoosh 0.55 (`Hit` 18 f before each change), big typed keys vol 0.36, one soft tick per small setup/aside word (`Ln` wrapper in Film.tsx, vol 0.2, same everywhere). Target mix -14 LUFS.
- **Facts:** 2 sources saved in `sources.md`, uncertain claims as "the story goes" / "nobody knows".
- **Promo must not hardcode phrases** (First Fire crashed with `phrase "The oldest" not in words.json`): export `cards()` from Film.tsx (the card start frames) and use `const C = cards()` in Promo.tsx. Open `/Promo` in Studio and check the console before reporting done.
- **Per-video options, NOT defaults (only The First Fire used them; owner 2026-12-11 "ab is video par dhyan na dena, agli videos par asar na pade"):** (superseded 2026-12-13: there is no default look; every video uses a different template per the rotation rule in `templates/INDEX.md`, the First Wheel theme included.) Do not copy the dark ember theme, per-scene lighting, loop ending or louder transition whoosh unless the owner asks for them in that video.
- **Loop ending (First Fire only):** the video does NOT end with the like/share/follow sentence (it breaks the loop and the voice of "Like" leaked). Script ends on the punch line; CTA lives in the caption only. Cut the voice in a silent gap (check energy per 50 ms, words.json timings can be off by 0.2 s), card 1 starts fully visible (`enter='none'`), the last card's backdrop melts back to card 1's colours, and a whoosh sits on the loop point. Promo must never fade in from blank.
- **Transition sfx recipe (First Fire only, use when asked):** `sk-big-whoosh-swipe.mp3` 0.5 at change-16 plus `wyz-boom-hit-soft.wav` 0.35 on the new card.
- **Promo voice silent in Studio:** many sfx Sequences use up Remotion's 5 shared audio tags. Put the voice `<Audio>` FIRST in Promo.tsx and add `Config.setNumberOfSharedAudioTags(40)` to remotion.config.ts (restart Studio).

## Measured style rules v2 (owner 2026-12-12; overrides the voice/SFX/motion lines above where they differ)
Source: deep reverse engineering of 14 reference reels, `D:\VideoArchive\refs\storymotion\DNA.md` (numbers),
`TEMPLATES.md` (3 buildable templates), per-reel eye notes `<id>/deep/eye.md`. Test build: `rm/2026-12-synthixx-style-test`.
- **Voice:** male Kokoro `am_liam` at speed 1.0 (owner's pick 2026-12-12; 3.5 w/s, melody spread 5.3 semitones vs af_bella 2.9;
  am_puck / am_fenrir are the backups). Never af_bella 0.76 again for this series. Loudnorm -13.5 LUFS.
- **Never still:** world/hero zoom ≥ 2 %/s forever, no stretch > 0.5 s without motion. Entries settle in 8-10 frames
  (fast-out ease, no overshoot), then drift. Camera/page moves use a soft-start soft-stop ease (else 1-frame spike).
- **Sound:** one soft sound per ARRIVING element (pop / materialise / tick / shimmer), 1-2 frames before the picture;
  exits silent; no whoosh by default. Music bed always on, ~10 dB under the voice.
- **Type:** small setup 2.5-4 % of height + one accent 5-8 % in a second face (condensed, italic serif or colour). No giant bold.
- **Ground:** clean light ground + soft contact shadows under every object; slow ornaments (stars ≤ 0.2°/f).
- **Events:** ≥ 1 visual event every 2 s (satellite, chip, ring, number, word). Picture leads the voice by 1-3 frames.
- Run `D:\VideoArchive\refs\storymotion\_scripts\deep.py` on the QA render and compare with the reference median row in DNA.md.
