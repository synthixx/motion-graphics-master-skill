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
The core comparison uses `01-documentary.md` (history Short), `02-promo.md` (app promo), and `03-explainer.md` (how-it-works). Extended craft tests are `07-typography-transition.md` (measured type, path text, footage-through-type and designed handoffs) and `08-audio-timing-qa.md` (real word timing, phrase groups, music A/B and encoded-frame review), `09-original-art-direction.md` (three divergent non-template creative briefs), `10-advanced-motion-physics.md` (frame-deterministic physical responses and continuity), and `11-stillness-and-restraint.md` (restraint, holds and non-product visual language), `12-shader-optics-and-loop-integrity.md` (aspect-correct shader optics and seamless loops), `13-procedural-material-world.md` (material authorship, lighting and camera), and `14-formation-choreography.md` (deterministic large-scale instancing and formation changes). `15-original-reference-technique-transfer.md` (three-source research, evidence vs inference, and original technique synthesis). `16-subject-owned-concept.md` (a synthetic product with a specific behaviour, brand ownership and no invented proof), and `17-expressive-choreography-and-secondary-action.md` (action readability, secondary response, overlap, material-appropriate motion and staging). Paste each brief as the whole prompt and supply identical source assets to every arm.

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

## V11 release benchmark (owner, blind)
V11 is tagged `v11.0` only after this benchmark is won (`docs/V11_MASTER_PLAN.md` M6).
- **Arms:** `old` = tag `v6.0.0`, `new` = the V11 branch. Use the same model and effort for both, and a fresh session per film.
- **Briefs:** `02-promo` (UI promo), `03-explainer`, `04-kinetic-type`, `05-data`. `01-documentary` stays in the 3-arm benchmark above.
- **Setup:** one empty folder per arm, each with the skill in its workspace scope.
  - **Move the user-level install aside first.** Otherwise both arms see V11: move `~/.claude/skills/motion-graphics-master` to `~/.claude/skills-backup/` and put it back afterwards.
  - `old`: `mkdir -p old/.claude/skills/motion-graphics-master && git archive v6.0.0 | tar -x -C old/.claude/skills/motion-graphics-master`
  - `new`: `cd new && python <repo>/scripts/install_skill.py --agent claude-code --scope workspace`
- **Run:** make the 8 films as `runs/old/<brief>.mp4` and `runs/new/<brief>.mp4`, then `python benchmark/blind_review.py runs -o review`.
- **Judge:** watch each brief with sound, then run `python benchmark/blind_review.py --score review results.md --need 3`.
- **Rule:** `new` must be picked on at least 3 of the 4 briefs, and `release_gate.py` technical must PASS on the `new` films.
- **After a win:** the owner tags with `git tag -a v11.0 -m "V11"`. Every reason the owner gives goes into `taste/verdicts.md`.

## V12 regression brief (the film that started V12)
`06-jarvis.md` is the script an outside reviewer judged "not right" on V11. A V12 run of it must show, with evidence:
- **Pronunciation:** `lexicon.json` has JARVIS (and any other caps name), and `lexicon.py vo` passes on the voice;
  nobody hears "J-A-R-V-I-S".
- **Layout:** `qa()` tags on the headline, captions and focal; `layout_check.py` PASS under 9x16 (nothing in the
  TikTok UI margins, nothing clipped, no text on text).
- **Visual writing:** `plan_check.py` PASS with no cliché WARN. "Use your computer for you" is SHOWN, with a pointer
  moving on its own and a task completing, never a robot next to a laptop. Real logos only where one exists (`logo.py`).
- **Repair:** `repair.py` reaches CLEAN in at most 2 rounds, and its ledger ships with the film.


## Selective integration scorecard

For the two extended briefs, score each blind film from 1–5 on each dimension and record one evidence-based reason. Do not let automated metrics replace listening or full-resolution viewing.

| Dimension | What the reviewer checks |
|---|---|
| Typography | shaping, legibility, hierarchy, spacing, stable anchors and safe areas |
| Motion | purposeful movement, continuity, easing, no accidental jumps or crawl |
| Transitions | seam cleanliness, compositional logic, no gratuitous effects |
| Timing | word/phrase alignment, rhythm, intentional holds and pauses |
| Audio | fair music audition, speech clarity, true peak and sound-to-picture timing |
| Story | clear idea, readable progression and memorable ending |
| Technical | correct dimensions, duration, frame rate, export integrity and reproducibility |

Do not declare a winner until the reviewer has watched every candidate with sound. The extended briefs are test specifications; they do not imply benchmark renders have already been produced. The new art-direction and motion-physics briefs specifically test whether the skill can leave familiar product/UI patterns behind when the subject demands another visual language.


## Reviewer calibration and failure diagnosis

The benchmark borrows two process ideas from the MIT-licensed [ECC](https://github.com/affaan-m/ECC) project: scores need observable evidence, and repeated failures should be captured and diagnosed before another blind retry. The adaptation below is specific to motion-design films; no ECC runtime, agent configuration or source code is imported.

### Score each dimension independently
For every arm and brief, use the same 1–5 anchors:
- **1 — broken:** the requirement is absent, misleading or materially harms comprehension.
- **2 — weak:** present but inconsistent, derivative or difficult to read.
- **3 — competent:** works reliably but has no distinctive craft advantage.
- **4 — strong:** clearly supports the brief with deliberate, controlled execution.
- **5 — exceptional:** unusually clear, original and coherent; the reviewer can point to specific frames that prove it.

Record a frame/time and a short reason for every score. Use N/A only when a dimension genuinely does not apply, and explain why. Do not calculate a single weighted winner score: it can hide a fatal weakness in story, typography, audio or brief fidelity. Keep the overall blind preference and its written reason separate from the diagnostic dimensions.

### Keep evidence and opinion separate
- **Observed:** what is visible or audible, with timestamp/frame.
- **Impact:** how it affects comprehension, emotion, hierarchy or finish.
- **Interpretation:** the likely design or implementation cause.
- **Repair hypothesis:** the smallest change expected to improve it.
- **Regression check:** what must remain correct after the repair.

Do not score a film higher because its plan sounds sophisticated, its code is complex, or its render took longer. Do not let automated metrics certify originality, emotional fit or visual taste. A reviewer must watch the complete encoded film with sound before choosing.

### Failure capture before retry
When a render, QA gate or agent workflow fails repeatedly, record the exact command/step, error, last successful state, expected versus actual files, relevant environment assumptions and the failing brief. Classify the cause as design, logic, state, environment, resource or policy. Run one discriminating check, then make the smallest reversible correction. After a code change, rerun the narrow failing check and the relevant regression suite. Never repeat the same action with slightly different wording and call that progress.

### Calibration discipline
Before judging a batch, agree what each dimension means for that brief. Review all arms side by side only after individual notes are written. A 4 must mean the same level across candidates. Keep disagreements visible; do not average away a split between reviewers. Preserve the original notes and key so later revisions can be compared honestly.


## Repeated paired trials: does the instruction actually help?

A passing renderer or a valid skill package proves that the machinery works. It does not prove that an agent follows the guidance or that viewers prefer the resulting film.

For any meaningful claim that a new direction rule improves output:
- Run at least **three independent paired attempts per brief**: baseline and candidate, each in fresh sessions. Use the same model identifier/configuration, effort, source assets, voice, prompt, tools, time budget and allowed dependencies within each pair.
- Randomize or interleave which arm is generated first. Preserve raw prompts, outputs, failures, timing and costs before anonymizing.
- Give the encoded films to a reviewer who did not build them. Hide the arm labels until the reviewer has recorded a preference and timestamped reasons.
- Score each film independently against the brief. Keep category evidence and reviewer disagreement visible; do not reduce the result to one weighted number.
- Record model ID when available, unknown fields honestly, tool calls, elapsed time, render duration, export validity, repair rounds and cost. If a run is interrupted or a tool is unavailable, preserve it as a failure/limitation rather than silently replacing it.
- Keep code/package CI, skill-discovery checks, instruction-following checks and human visual preference as separate evidence layers.

Three pairs are a minimum exploratory signal, not statistical proof. Repeat on independent briefs and reviewers before generalizing. If the candidate only improves one style or one subject, keep the learning scoped to that context. A new rule must not be promoted from a single attractive film.


## Blind review utility

After rendering the same brief for each arm, arrange files as:

```text
runs/
  none/01-documentary.mp4
  old/01-documentary.mp4
  new/01-documentary.mp4
  none/02-promo.mp4
  old/02-promo.mp4
  new/02-promo.mp4
```

Build the review page:

```bash
python benchmark/blind_review.py runs -o review
```

Open review/blind.html. Candidate labels are shuffled per brief and video files are copied under anonymous labels. Do not open review/key.json until the reviewer has submitted their choices. The page synchronizes playback, seeking and speed; frame-step buttons use the probed frame rate. All candidates start muted, and Listen auditions one soundtrack at a time. A warning appears if dimensions, frame rates or durations differ; normalize these before judging where possible.

Paste the copied results into results.md, then resolve the anonymous labels:

```bash
python benchmark/blind_review.py --score review results.md
```

The review tool is a convenience, not a judge. A person must watch the complete encoded films and write timestamped reasons. Do not treat a browser control, script score or metadata match as proof of visual quality.
