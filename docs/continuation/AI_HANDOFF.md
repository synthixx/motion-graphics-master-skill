# AI Handoff Contract

This document is the entry point for any AI model or human continuing work in this repository. Read it before changing code.

## Mission

Continue the Motion Graphics Master improvement programme defined in [MASTER_PLAN.md](../MASTER_PLAN.md). Improve the visual-design and animation engine while preserving the existing production workflow and all working features.

## Mandatory reading order

1. [../MASTER_PLAN.md](../MASTER_PLAN.md)
2. [STATUS.md](STATUS.md)
3. [ROADMAP.md](ROADMAP.md)
4. [ARCHITECTURE_MAP.md](ARCHITECTURE_MAP.md)
5. [DECISIONS.md](DECISIONS.md)
6. Repository root [SKILL.md](../../SKILL.md)
7. [../../references/motion-craft.md](../../references/motion-craft.md)
8. [../../references/style-profile.md](../../references/style-profile.md)
9. [../../skill-training/ROUND_1_RESEARCH.md](../../skill-training/ROUND_1_RESEARCH.md)

Then inspect the actual source and tests relevant to the next task. Do not trust summaries in this file over current code.

## First 30 minutes on a new model/session

1. Confirm repository, branch, HEAD SHA and clean/dirty status.
2. Confirm you are on the authorised working branch. Do not switch to or write to `main`.
3. Read the mandatory documents and recent git history.
4. Inspect the source, tests and callers for the task. Search for the function/API before editing.
5. Run the narrowest existing tests and record baseline results.
6. Read the current STATUS and ROADMAP. Resume the first incomplete, unblocked high-priority task.
7. If status is stale or contradicted by code, update it with evidence and explain the discrepancy.

## Engineering rules

- Preserve all existing workflow steps, CLI commands, file formats, templates and compatibility unless an owner-approved change says otherwise.
- Never delete, rename or rewrite `legacy/storymotion/`.
- Do not rewrite the renderer or engine wholesale.
- Before editing an existing function, inspect all call sites and tests.
- Prefer small, composable, typed/documented primitives with explicit inputs and deterministic outputs.
- Avoid new dependencies unless the benefit is compelling. No paid API or mandatory hosted service.
- Never use frame-time randomness. Seed procedural systems from stable scene/shot IDs and explicit seeds.
- Do not rely on current wall-clock time, nondeterministic browser state or hidden global state in render calculations.
- Make frame N independently reproducible; test direct seek and sequential render equality.
- Respect performance on modest hardware. Provide a quality/performance preset or fallback when useful.
- Never use user media or private reference footage in a public commit.
- Record asset source, licence and attribution.
- Do not invent reference observations. Mark evidence confidence and access status.
- Avoid clone-like copying. Reconstruct underlying design/motion principles with original content.
- Do not mark a feature NATIVE until source and test evidence support it.
- Do not update release version or manifest without checking release conventions and owner approval.
- Do not merge, force-push, delete branches, publish releases or change licensing.

## Required feature workflow

For each task:
1. State the user-visible problem and target outcome.
2. Inspect current implementation and call graph.
3. Classify the capability: NATIVE, COMPOSABLE, NEW PRIMITIVE, EXTERNAL or NOT VERIFIED.
4. Propose the smallest safe implementation.
5. Add/adjust tests before or with implementation.
6. Implement with backward compatibility.
7. Run targeted tests, then relevant full checks.
8. Render a minimal fixture where visual behaviour is involved.
9. Inspect representative frames and playback; if unavailable, explicitly state that visual validation is not done.
10. Measure performance and note hardware/dependency requirements.
11. Update architecture map, roadmap, decision log, status and relevant user docs.
12. Commit on the authorised working branch with a precise message.

## Evidence language

Use these exact statuses:
- **CODE-INSPECTED** — source read, but not executed.
- **TESTED** — named automated test executed and passed.
- **RENDERED** — actual output produced.
- **FRAME-INSPECTED** — rendered frame(s) visually inspected.
- **PLAYBACK-INSPECTED** — actual moving output watched.
- **NOT-VERIFIED** — insufficient evidence.

A source page or video description is not a watched video. A test pass is not proof of visual quality. A screenshot is not proof of temporal smoothness.

## Handoff at the end of every session

Update STATUS.md. Include exact commit SHA and branch. Include commands and outputs/results for tests. If no render was produced, say so. Write the next three tasks as actionable file-level tasks. Do not finish with a vague “continue improving”; the next agent must know exactly what to open and what to do.

## Conflict resolution

If user instruction conflicts with this handoff, follow the user's latest explicit instruction unless it would destroy protected data, violate licence/safety constraints or exceed granted authority. If code and documentation conflict, code is the behavioural truth; update docs after verifying the implementation. If two docs conflict, record the discrepancy in DECISIONS.md and preserve the safer, less destructive behaviour.
