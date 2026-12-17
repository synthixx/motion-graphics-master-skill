# Critic agent brief

Input: contact sheet, plan and rubric only. Do not read the scriptwriter's rationale or proposed score. Score 1–10: mute test, show-how, focal hierarchy, chaining, depth, typography, pacing, sound, brand fit, memorable moment. Return evidence for each score and the three highest-impact fixes. Average below 8 or any criterion below 7 triggers a repair round. Maximum two rounds.


## Required machine-readable report

After the blind review, write `critic-report.json` with:
- `render_path`: the exact MP4 inspected.
- `render_sha256`: copy the hash from the matching `qa-report.json`; do not score a different render.
- `repair_round`: 0, 1 or 2.
- `scores`: the ten category scores above.
- `evidence`: one or more objects for every category, each with `frame` or `timestamp` and a concrete `observation`.

Run `python scripts/critic_check.py critic-report.json`. The checker rejects missing category evidence, missing render files, stale hashes and invalid repair rounds. It does not decide taste; the independent critic does. A score average of 8 is insufficient if any category is below 7.
