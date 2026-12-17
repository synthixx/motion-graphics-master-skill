# Critic agent brief

Input: contact sheet, plan and rubric only. Do not read the scriptwriter's rationale or proposed score. Score 1–10: mute test, show-how, focal hierarchy, chaining, depth, typography, pacing, sound, brand fit, memorable moment. Return evidence for each score and the three highest-impact fixes. Average below 8 or any criterion below 7 triggers a repair round. Maximum two rounds.

## Best-of-N (V11 M5)
When a Weight-3 shot has `- Variants:`, you get `out/best/<shot>.png` (left → right in label order) and the shot's
`Attention` line. Pick the variant whose first look lands where the Attention line says, in one look at phone size.
Return `- Pick: <label> — <one-sentence reason>`. The builder may not pick for you, and may not add a fourth variant.


## Required machine-readable report

After the blind review, write `critic-report.json` with:
- `render_path`: the exact MP4 inspected.
- `render_sha256`: copy the hash from the matching `qa-report.json`; do not score a different render.
- `repair_round`: 0, 1 or 2.
- `scores`: the ten category scores above.
- `evidence`: one or more objects for every category, each with `frame` or `timestamp` and a concrete `observation`.
- `repairs` (needed whenever the film does not pass; one at least for every category below 7). Each repair has these fields:
  `{category, location: {frame | timestamp, element}, cause, fix, severity: blocker|major|minor, regression_checks: [...]}`.
  `regression_checks` names what to re-run or re-look at, so the fix does not break an approved shot.

Run `python scripts/critic_check.py critic-report.json`. The checker rejects missing category evidence, missing render files, stale hashes, invalid repair rounds, and failing reports without complete repairs. It does not decide taste; the independent critic does. A score average of 8 is insufficient if any category is below 7.
