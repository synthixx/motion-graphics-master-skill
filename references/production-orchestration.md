# Production orchestration protocol

This protocol makes production resumable and consistent across hosts. The roles below are responsibilities, not a promise
that every host can launch separate agents. Use specialist subagents when supported; otherwise run the roles sequentially
in the same agent with separate review passes.

## Role sequence and hand-off artifacts

| Role | Responsibility | Required hand-off |
|---|---|---|
| Intake | Classify topic/script/voice/footage, capture format, audience, constraints and user-owned assets | Project input contract and source inventory |
| Researcher | Verify factual claims, dates, names and source provenance; skip only when no external claims are needed | Source notes or explicit `not_run` reason |
| Director | Generate five distinct routes, score them, choose one, document rejected routes and lock the Visual Bible | Creative routes, chosen route, Visual Bible |
| Storyboarder | Convert meaning into beats and shots, use creative blueprints, align to real voice timing and annotate scene pattern IDs | Beat map, storyboard and schema-valid visual plan |
| Asset builder | Design hero assets, collect only needed media, record source/licence and verify asset files | Assets plus provenance manifest |
| Animator | Build Remotion scenes and purposeful transitions; preserve visual system and deterministic timing | Project source, typecheck and draft render |
| Sound designer | Keep voice/music/SFX on separate buses, design event-specific sounds and measure the final mix | Sound plan, audio assets and mix report |
| QA engineer | Check timing, media, fonts, dimensions, FPS, duration, black/frozen frames, sound stream and rights | QA report and exact render evidence |
| Critic | Independently judge story clarity, visual originality, composition, motion, continuity and sound | Critic report tied to the exact MP4 and frame/time evidence |
| Delivery | Package final render, project files, credits, known limits and review notes | Delivery manifest and user approval |

## Stage ledger

New project templates already contain an all-pending ledger. For an older project, add it once; rerunning `init` is safe
and validates an existing ledger without resetting progress:

```bash
python scripts/pipeline_state.py init studio-project.json
python scripts/pipeline_state.py next studio-project.json
```

After a stage finishes, store its real evidence and artifacts:

```bash
python scripts/pipeline_state.py set studio-project.json --stage direction --status passed \
  --artifact creative-routes.json --artifact visual-bible.json \
  --evidence director-notes.md
python scripts/pipeline_state.py check studio-project.json
python scripts/pipeline_state.py next studio-project.json

# If an upstream brief or direction changes, invalidate that stage and everything after it.
python scripts/pipeline_state.py invalidate studio-project.json --from-stage direction \
  --reason "The approved visual direction changed."
```

When the next step needs user approval, mark it blocked and approval pending. Do not continue past it:

```bash
python scripts/pipeline_state.py set studio-project.json --stage assets --status blocked \
  --approval pending --note "Waiting for approval before using a paid external asset."
```

The state file is the source of truth for resuming. Never rerun passed stages blindly. If an upstream input changes, use
`invalidate` to reset that stage and every downstream stage together. Previous evidence is archived in each stage's
`history`; the old PASS is not treated as current evidence.

## Gate rules

- Stages must remain in the documented order; only one stage may be active or blocked at a time.
- A stage cannot pass without at least one evidence reference.
- A stage marked `not_run` or `blocked` must explain why.
- Approval pending/rejected blocks the stage. Final delivery cannot pass without explicit user approval.
- The next stage is not started until every earlier stage is passed or explicitly marked not_run.
- A failed gate gets at most two targeted repair rounds. If it still fails, stop and show the exact failure/evidence to the user.
- Do not claim a gate passed because a file exists; run the relevant checker and inspect the actual output.

## Host fallback

If separate agents are unavailable, use these same role headings as sequential internal passes. Keep the Director as the
single owner of the visual world; let the Critic review independently in a fresh context when possible. Never split scene
construction across workers in a way that changes the film's Visual Bible or motion grammar.

## Minimum human approval points

Ask before paid asset purchases, publishing externally, changing a user-supplied script/voice, or accepting a material
creative direction that conflicts with the brief. Final delivery remains unapproved until the user has reviewed it.
