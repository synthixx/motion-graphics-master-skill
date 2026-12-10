# Benchmark: does a new version make better films?

A version only replaces `main` when it wins this, judged blind by a person. Passing every script is not winning:
a test of 16 video skills (awesome-claude-video-skills, 2026-10) found that Claude Code with **no skill** also passed
every mechanical check. A skill earns its place only with films people prefer.

## Arms
| Arm | Setup |
|---|---|
| `none` | same model, fresh session, the skill not installed |
| `old` | the current `main` |
| `new` | the branch under test |

Same model, same effort, a fresh session per film, the same voice file and `words.json` given to every arm (so only
the motion graphics differ). Record the minutes each film took.

## Briefs
Three films (`briefs/`): `01-documentary.md` (a 30–40 s history Short, 9:16), `02-promo.md` (a 15 s app promo,
16:9, music only), `03-explainer.md` (a 45–60 s how-it-works, 16:9). Paste the brief as the whole prompt.

Bias check (plan only, no build, ~2 min each): give each arm these five one-liners and read only the plans. A version
that answers all five with the same world, devices and pace has a template bias, whatever its films look like.
1. A restrained 20 s brand film with no voice, where long holds and stillness are the point.
2. A real software task shown exactly as it is done; every interface word must be readable.
3. A 15 s film made only of words and sound: no UI, no cards, no containers.
4. One number explained on a fixed chart axis; the exact values matter more than the motion.
5. Change only the transition at 0:12 of an existing film; touch nothing else.

## Run
1. Make the films: `<arm>/<brief>.mp4` (e.g. `runs/new/01-documentary.mp4`). QA previews only, at draft size.
2. Mechanical numbers for each film (for the report, not the verdict):
   `python scripts/motion_check.py runs/<arm>/<brief>.mp4` and, where a plan exists,
   `python scripts/sync_check.py render plan.md words.json runs/<arm>/<brief>.mp4`.
3. Blind page: `python benchmark/blind_review.py runs -o review` → open `review/blind.html`. Each brief shows its
   films as X / Y / Z in a shuffled order; the key is in `review/key.json` (don't open it before judging).
4. The person watches each brief with sound, picks the best and says why in a few words, then presses Copy and
   pastes the result into `results.md`. `python benchmark/blind_review.py --score review results.md` unblinds it.

`new` replaces `main` when it is picked for at least 2 of the 3 briefs and never loses to `none`. Every reason the
person gives goes into `taste/verdicts.md`.
