# v16: where the work stands

Read this first in every session. The plan and the prompts: [V16_PLAN.md](V16_PLAN.md). Branch: **`v16-build`** (the plan says `v16/build`; git
refuses that name while the older local branch `v16` exists). It starts from `origin/main` = v15.8.0. Local `main` is 3 commits behind. Never push to main.

**Owner, 2026-12-29: Barish is finished with. New films only; do not use it as a test, an example or a source of pictures.**

**State: ready. v16.0.0 waits in a pull request from `v16-build` to `main`; the owner merges it. No tag and no release were made.**

| Session | State |
|---|---|
| 1. UI and stage | done 2026-12-29 |
| 2. Prompt engine and sentence visuals | done 2026-12-29 |
| 3. Design system, storyboard | done 2026-12-29; no style pack (owner: no fixed templates), no `taste/board/` pictures (he has no Reel, Pinterest pictures belong to others) |
| 4. Test film | done 2026-12-29, producer: pass |
| 5. Release v16.0.0 | pull request open |

## Sessions 3 to 5: what exists
- `design.json` for each film, `scripts/design_check.py` (Chrome measures, the script judges), `film/board.py` (`storyboard.png`, `--shot`, `--thumbs`, `--animatic`). The hand-made `storyboard.html` is gone from the road; only an edit of real footage still sketches on its stills.
- `stage.js`: clear glass that bends the real scene, pictures printed on bodies. `mix.py`: rests in the music.
- `start.py redo` and `render.mjs --redo a-b`, `start.py brand`, `- Budget: low`.
- `legacy/`: 21 guides of the pipeline from before v15 and `storymotion`. 13 guides on the main road.
- The film: `film/studio-v16/`, 15 s. Its clips are Mixkit recordings, fetched by `footage.py`, not in git. Old and new side by side: `docs/results/studio-v15-v16.jpg`.

## What the producer and the director said
- Shots: redo first (the ending did not answer the opening, sentence 3 was not on screen, 1 and 2 looked alike), rebuilt, then pass. Stills: redo first (small words at 3.7 s, too much sky), repaired, then pass. Film: pass, judged by picture only.
- Old against new, sentence by sentence: the new one each time, the ending narrowly.
- **Weakest sentence: "Say it once.", at 4.9 s.** The typed command is small under an empty upper third and little else moves for 1.5 s. The size he proposed (72 px) does not fit the field.
- Small: at 7.6 s the tag "Captions" covers one letter for a moment; the mark sits high on its slab.

## Checked
Whole suite once: 48 files, 453 tests, all pass. Film: smooth, mix (-14.6 LUFS, -1.0 dBTP), motion, flashes, design: pass; one planned hit at 13.5 s counts as a jump. Pack: exactly 200 files. A fresh install in an empty folder runs `start.py next` for a new film: it prints step 1. Full render 1080x1920: 450 frames in 7 min 54 s with 3 workers (GTX 970). The same frame twice is equal to the eye (over 45 dB), no longer the same file: glass and prints differ in single bits from run to run.

## NOT RUN
- Nobody has heard the sound or watched the film at full speed; levels were measured, pictures were looked at.
- Export from the Studio: it needs the owner's approval. The film opens there; shot 3 was black at first (an interface drawn before Chrome had painted it), repaired in `ui.js`, then 12 of 12 frames were right.
- `start.py redo` on the big film; it was tested on a small one, where the other parts stayed byte for byte the same.
- A blind comparison with v15.8.0 by people; small models; a film over 30 s; macOS and Linux with the stage; Codex, Gemini CLI, Cursor.

## Session 1: what exists
- `film/ui.js`: an `.html` file becomes a canvas; its state comes only from t. Chrome 157+: `drawElementImage`. Older: a playwright screenshot while
  rendering, an SVG picture while playing live. Both say that Chrome 157 is needed.
- `film/stage.js`: slabs with interface on them, one softbox sun, sky light, lens, camera. 4 samples (draft) or 64 (final), seeded.
- `film/render.mjs`: a film with `live: true` is prepared for every sub-frame, so interface and 3D blur too. `--quality draft|final`; sheet, strip and `--scale` are drafts.
- `film/stage-demo/`: shot S4, 2.8 s. Its five clip pictures are made with stage.js itself (`clips/make.py`).
- three.js: installed by `start.py doctor --fix`, in THIRD_PARTY.md. `engine.py open` brings it into the Studio project.

## Measured on this computer (GTX 970, i5-7500, Chrome 159)
| What | Result |
|---|---|
| Final frame, 1080x1920, 64 samples, motion blur | about 1.2 s for each worker; 0.63 s a frame with 2 workers (84 frames in 53 s) |
| Live preview in Chrome 156 | 18 ms a frame (median), 37 ms worst |
| Same frame twice | same file (sha1), also with other frames before it |
| A film without ui.js and stage.js | two stills of a fresh `start.py new` film: same files as with v15.8.0 (instead of Barish, on the owner's word) |
| Screenshot path (Chromium 156) against the direct path | PSNR 41 dB |

## Does the Studio show it?
**Yes.** `engine.py open film/stage-demo` works, the Studio's own `look` draws every frame, and its sandboxed page draws in Chrome 156 and 159.
- **Not in the browser pane of the Claude app**: there every film in the Studio is black, older projects too. The pane refuses requests from the
  Studio's sandboxed frame. Use Chrome for the Studio; in the pane use `node film/render.mjs <film> --preview`, which works.
- Export from the Studio: **NOT RUN** (it needs the owner's approval in the Studio). `engine.py` has the same sub-frame code as render.mjs.

## What is weak in the shot
- The headline is 6 % of the frame height, not 9 %: "without your yes." on one line is wider than the frame at 9 %. Decide in session 3: three lines or a smaller number.
- The button goes down by itself. No hand and no pointer shows that it is *her* yes.
- The far clips show narrow crops; the fourth and fifth are hard to read as pictures. The small numbers on clips and ruler are texture, not information.
- The ground is empty on the lower right. Only ceramic exists; glass, metal, film and paper do not.
- Sound is one click and five wooden taps without music: `mix.py` says FAIL on loudness (-19.3 LUFS). Session 4 brings the music.

## Session 2: what exists
- `prompt.md` (12 lines, each marked user, real or guess) is the end of step 1; `visuals.md` (one card for each line of the script) is the start of step 4. Cards in `references/steps.md`, checks in `scripts/step_check.py`, both shown by `start.py next`. Older films, edits and films whose shots were approved go on without them.
- `spec.md`: every shot names its `- Cards:`.
- Words: small, living in the picture, never twice in the same place or motion, some cards without. The old "headline on top" rules are gone from all references.
- `references/motion-craft.md`: what 35 product films, explainers and interface pieces do (12 of them 1-9 minutes long): real things only, ground, handoffs, words, camera, liquid glass and other materials, the form of long films, ten things only code can do. Method only; no picture, name or text of them is in the repo.
- **No finished shots for new films**: `shots.js` is not offered any more and stays only for old films.
- **No invented signs**: a card names the file or address of every mark, icon, screen, photo and face (`- Real:`); a film.mjs with the small signs of parts.js fails at the stills step. Each film has one `- Showpiece:`.
- `film/studio-v16/`: the test film as pages only. All five step checks pass. The producer has **not** judged its story yet, so `next` stops at step 2.

- Tests: the whole suite passes (47 files). Pack for the Claude app: 200 files, `film/barish/spec.md` left it to make room.

### Not done, or not known
- One long lesson was watched as pictures from start to end; its voice and music could not be read from the page. Nothing here was learned by ear.
- Sheets of frames were looked at (up to 40 a film), single moments closer. Nobody watched at full speed.
