# Contributing

Thanks for helping improve Motion Graphics Master. Contributions should make films clearer, more original, more
reliable or easier to install—not merely add movement for its own sake.

## Before opening a change

1. Read `SKILL.md`, the relevant `references/` brief and the implementation-status document.
2. Preserve user scripts and media; never fabricate claims, timestamps, asset rights or QA results.
3. Keep Remotion dependencies pinned. Add a real fixture before introducing a renderer or dependency.
4. Do not modify the separate `legacy/storymotion/` skill as part of a root Motion Graphics Master change.
5. Add or update tests and record what was actually rendered and inspected.

## Local checks

```bash
python scripts/install_skill.py --selfcheck
python scripts/pattern_catalog.py --check --plan examples/visual-plan.example.json --require-patterns
python scripts/pipeline_state.py --selfcheck
python scripts/pipeline_state.py check examples/studio-project.example.json
python scripts/pipeline_state.py --selfcheck
python scripts/pipeline_state.py check examples/studio-project.example.json
python -m unittest discover -s tests -p 'test_*.py' -v
python scripts/route.py --selfcheck
python scripts/beat_map.py --selfcheck
python scripts/render.py --selfcheck
python scripts/qa_check.py --selfcheck
python scripts/studio_check.py --selfcheck
python scripts/storyboard_check.py --selfcheck
python scripts/critic_check.py --selfcheck
python scripts/visual_compile.py --selfcheck
python scripts/reference_lab.py --selfcheck
python scripts/sound_check.py --selfcheck
python scripts/release_gate.py --selfcheck
python scripts/moves_catalog.py --check
```

For the Remotion fixture, follow `tests/remotion-worlds-smoke/` and the GitHub Actions workflow. Do not report a
render test as passing unless the MP4 exists and ffprobe can inspect it.

## Pull requests

- Explain the user-facing problem and behavior change.
- Include test commands and real results.
- Include before/after renders or contact sheets for visual changes.
- List untested hosts, platforms, models or dependencies.
- Keep changes focused; avoid unrelated formatting or generated-file churn.
