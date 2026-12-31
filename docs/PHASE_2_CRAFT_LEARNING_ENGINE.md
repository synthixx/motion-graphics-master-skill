# Phase 2 — Craft Learning Engine Design

**Date:** 2027-01-01  
**Status:** design approved for isolated prototype; no runtime changes in this commit  
**Related:** `docs/ECC_LEARNING_AND_EVALUATION_ADAPTATION.md`, `docs/PHASE_1_BASELINE_AUDIT.md`

## Objective

Give Motion Graphics Master a safe way to learn reusable visual-design and motion-craft lessons from reviewed projects, without silently rewriting its own instructions or duplicating the existing production memory.

The learning engine is a **candidate knowledge ledger**, not an autonomous self-modifying agent.

## Boundary with existing memory

Keep responsibilities distinct:

- `scripts/memory.py` remains the source for rejected failure patterns, brand rules, and six-part project style history. Preserve its commands and JSON compatibility.
- The craft ledger captures nuanced, evidence-backed lessons that cannot be represented well as a regex guard or a six-field style summary: composition, art direction, typography, material/light, motion physics, camera language, transition logic, and sound-aware movement.
- Project taste remains project-scoped. General craft lessons require stronger evidence across independent briefs.
- The ledger must not silently write to `SKILL.md`, `references/`, templates, renderer code, or global user memory.

## Learning lifecycle

`OBSERVED → TESTABLE → TESTED → ACCEPTED | REJECTED | DEFERRED`

1. **Observe:** record a human correction, a confirmed production defect, or a reviewed successful technique.
2. **Atomize:** write one trigger and one actionable decision. Avoid broad rules such as "make it more premium".
3. **Scope:** choose `project`, `brand`, or `craft`. Only craft-scoped lessons can be considered for cross-project reuse.
4. **Provenance:** record the originating film/review, evidence location, and external source revision/licence if relevant.
5. **Test:** compare the lesson enabled vs disabled on the same brief and settings. Preserve the baseline output.
6. **Review:** human review decides originality, relevance, legibility, polish and whether the lesson generalizes.
7. **Promote:** accepted lessons produce a reviewable proposal/diff. A maintainer explicitly applies it.
8. **Reject or defer:** retain the reason so the same weak idea is not repeatedly rediscovered.

## Candidate record

The prototype should validate records against this conceptual shape:

```json
{
  "id": "CL-0001",
  "created_at": "2027-01-01",
  "domain": "composition",
  "scope": "craft",
  "status": "observed",
  "trigger": "A large typographic hero shares the frame with a moving object",
  "action": "Reserve a stable negative-space corridor along the object's travel path",
  "why": "The title and moving object compete for the same focal region",
  "confidence": 0.55,
  "evidence": [
    {
      "kind": "human_review",
      "project": "sample-film",
      "location": "00:04.2",
      "observation": "The moving object crosses the title and obscures two words"
    }
  ],
  "provenance": {
    "kind": "internal_review",
    "url": null,
    "revision": null,
    "license": null
  },
  "tests": [],
  "decision": null
}
```

The example is illustrative, not an active design rule. Never fabricate evidence, dates, upstream revisions or test results. Confidence is an evidence summary, not a model's certainty score.

## Evidence strength

- **Weak:** one unverified model suggestion or one ambiguous observation. Keep as observed; do not promote.
- **Moderate:** a specific human review finding or a repeatable deterministic defect with a traceable render location.
- **Strong:** the same insight improves controlled comparisons across at least two independent briefs and receives human approval.
- **Project preference:** an explicit user preference is authoritative for that project, but does not become a universal craft law.

A numeric confidence value may be displayed, but promotion is governed by evidence and review gates, not a numeric threshold alone.

## Proposed prototype interface

The first implementation should be a dependency-free Python utility, stored outside the production path and writing only to the selected project's `taste/craft-learnings.json`.

Proposed commands (final flags may be adjusted to match the repository's CLI conventions):

- `craft_learning.py add <project> --domain ... --scope ... --trigger ... --action ...`
- `craft_learning.py attach-evidence <project> <id> --kind ... --location ... --observation ...`
- `craft_learning.py list <project> [--status ...]`
- `craft_learning.py test-result <project> <id> --brief ... --arm ... --result ...`
- `craft_learning.py decide <project> <id> --accept|--reject|--defer --reason ...`
- `craft_learning.py propose <project>`
- `craft_learning.py --selfcheck`

The utility must:
- validate domain, scope, status, evidence and decision fields;
- write atomically (temporary file + replace);
- refuse duplicate IDs and malformed records;
- preserve unknown future fields when loading/saving;
- never read raw conversation transcripts automatically;
- never execute or import external repository code;
- never change production files;
- generate a proposal for explicit maintainer review only;
- include a selfcheck and unit tests for all state transitions and safety boundaries.

## Initial domains

`art_direction`, `composition`, `typography`, `procedural_2d`, `procedural_3d`, `shader_material`, `lighting`, `camera`, `motion_physics`, `transitions`, `colour_finishing`, `sound_motion`, `continuity`.

## Evaluation protocol

For each candidate lesson, define one or more fixed briefs and compare:

- baseline: current skill, no candidate lesson;
- candidate: same skill with the candidate lesson available;
- where practical, no-skill control for capability-level benchmarks.

Hold model, effort, source assets, resolution, FPS, duration and audio constant. Keep outputs blind for human review. Mechanical checks are reported separately from creative review.

A lesson is not accepted merely because it increases visual complexity, effect count, movement frequency or model confidence. It must improve the intended communication and design quality without harming other dimensions.

## Safety and compatibility gates

- No automatic self-modification.
- No silent edits to existing memory or skill guidance.
- No changes to renderer, templates, `storymotion/`, workflow, or CLI behaviour.
- No third-party code copied into the project through this learning system.
- Project data stays in the project; no secrets or unnecessary personal information.
- All proposed changes are reversible and have a regression test.
- If any test is not run, report `NOT RUN`; do not infer success.

## Phase 2 exit criteria

1. A standalone utility and schema exist with no new runtime dependencies.
2. Add/list/evidence/test/decision/proposal lifecycle is covered by tests.
3. The existing `memory.py` selfcheck and behaviour remain unchanged.
4. A test project proves that a candidate can be recorded and reviewed without changing production files.
5. The utility is included in the portable package only after the installer file-count and CI gates are verified.
6. No lesson is promoted into core skill guidance until Phase 3 visual experiments provide evidence.
