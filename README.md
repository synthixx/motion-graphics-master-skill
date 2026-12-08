# motion-graphics-master

A Claude Code skill that turns **a topic or a script** into a premium, non-flat motion-graphics video in
[Remotion](https://www.remotion.dev), without the user having to explain anything about motion design.

**The visual plan is the product.** Before any code, the skill writes one visual idea per sentence by hand, all living in
ONE world around ONE hero object, and verifies every idea twice: by a linter (`plan_check.py`) and by five tests
(mute, show-HOW, one focal object, chained, depth). Code comes last; a labelled contact sheet and a critic subagent check
the result on screen. It never renders the final video: it opens Remotion Studio and you render.

## What it does
| Step | What happens |
|---|---|
| 1 Script | topic → facts with 2 sources, hook ≤ 14 words, one sentence per line (or keeps your script) |
| 2 Timing | your TTS/voice → `words.json`; `voice_check.py` catches noise bursts, clicks, dead air |
| 3 Plan | `plan.md`: World + Hero + Look, then one block per sentence from a catalog of ~40 visual devices |
| 4 Verify | `plan_check.py` = PASS and all 5 tests ✓ (an honest `?` fails the check) |
| 5–7 | real/legal assets only, `new_project.py` scaffold + kit (camera with motion blur, parallax, materials, shadows, light sweep, blur-in words…), 4–10 SFX on visual events |
| 8 QA | parallel stills → labelled contact sheet → fix → critic subagent → fix its top 3 |
| 9 Deliver | Remotion Studio opens; you render |

**Fast lane:** the voice runs in the background while the plan and the film are built on estimated timing, a cheap side
worker makes SFX/captions, and QA stills render 3 at a time. Same quality, about half the wall time.

**Token discipline:** references are read only at the step that names them; scripts do the mechanical work.

## Install
Copy this folder into your skills directory:
```bash
git clone https://github.com/synthixx/motion-graphics-master-skill ~/.claude/skills/motion-graphics-master
```
Then ask Claude Code for a "motion graphic video" about a topic, or paste a script.

Requirements: Node 18+ (Remotion 4), Python 3.10+. `sheet.py` needs Pillow; `voice_check.py` / `splice_line.py` need
numpy + soundfile (`uv run --with pillow --with numpy --with soundfile python …` works without installing).
Self-checks: `python scripts/plan_check.py --selfcheck`, `scripts/new_project.py --selfcheck`, `scripts/est_timing.py --selfcheck`.

## Layout
```
SKILL.md                 the loop, the 5 tests, failure table, QA checklist
references/              script.md, visual-devices.md, plan-format.md (with a real worked example), premium.md, sound.md, critic.md
assets/kit/              mg.tsx (motion primitives), fonts.ts
assets/fonts/            Inter 400/700, JetBrains Mono 700 (SIL OFL 1.1)
assets/template/         tsconfig, remotion.config, qa-stills.mjs (parallel stills)
scripts/                 new_project.py, est_timing.py, plan_check.py, sheet.py, voice_check.py, splice_line.py
```

## License
Code and docs: MIT (see `LICENSE`). Fonts: Inter (© The Inter Project Authors) and JetBrains Mono
(© The JetBrains Mono Project Authors), both under the SIL Open Font License 1.1 (`assets/fonts/OFL.txt`).
Remotion has its own license: free for individuals and small teams, companies may need a paid license.
