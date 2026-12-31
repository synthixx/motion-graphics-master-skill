# Phase 5 — Independent Creative Critique & Repair Protocol

**Purpose:** Make creative review more specific and useful while preserving the existing `critic_check.py`, render hash, evidence, repair rounds and release gates.

## Separation of responsibilities

- **Director:** proposes and authors the visual system.
- **Builder:** implements the approved plan.
- **Critic:** evaluates the rendered film against the brief, without defending the plan.
- **Owner/reviewer:** decides whether the result communicates and feels right.
- **Learning ledger:** records a candidate lesson only after evidence is attached.

When the same model must perform more than one role, use a fresh critique pass with the brief and render evidence, not its own hidden planning rationale. This is still not independent human validation.

## Review order

1. Watch the whole film once at delivery size with sound, without pausing.
2. Write the one-sentence message the film actually communicated.
3. Watch again and note exact frame/time evidence for each concern.
4. Inspect typography, composition and movement at phone size.
5. Inspect detailed frames at full resolution for shaping, edges, texture, lighting and render defects.
6. Run existing technical gates and inspect the exact encoded MP4, not only the source composition.
7. Propose at most two focused repair rounds. Every repair includes cause, location, fix, severity and regression checks.
8. Rewatch the complete film after repair. A local improvement that damages continuity is not a win.

## Creative rubric

Score 1–10. Scores require an observable reason and at least one timestamp/frame reference.

| Dimension | Review question |
|---|---|
| Brief fidelity | Did it preserve the user's intent, exact copy, facts, brand constraints and format? |
| Message clarity | Can a viewer explain the central idea after one watch? |
| Originality | Does the visual idea arise from this subject rather than a generic motion-graphics recipe? |
| Art direction | Do composition, palette, type, materials, lighting and camera form one coherent but flexible visual language? |
| Focal hierarchy | Is the intended first/second/third read clear at phone size? |
| Composition | Are scale, negative space, visual mass, silhouette and eye path deliberate? |
| Typography | Are spelling, shaping, hierarchy, contrast, spacing, line breaks and reading holds correct? |
| Motion craft | Does movement have cause, weight, timing, continuity, follow-through and a meaningful settle? |
| Depth/material | Are perspective, occlusion, light response, texture and shadows coherent? |
| Sound and rhythm | Do voice, music, effects, silence and visual beats support one another? |
| Story progression | Does each scene change understanding or emotion and lead to the next? |
| Finish | Are edges, grain, colour, audio, export and final frame intentional? |

This expanded rubric complements, rather than silently changes, the existing ten-category machine-readable critic schema. Use the existing ten categories for the automated report; record expanded human notes alongside it.

## Severity

- **Blocker:** factual error, wrong words, broken render, unreadable essential copy, missing scene, severe brand violation.
- **Major:** message unclear, focal hierarchy broken, distracting motion, poor continuity, severe audio masking, obvious visual mismatch.
- **Minor:** local spacing, timing or finishing improvement that does not change comprehension.

## Repair contract

Each repair record includes:
- category;
- frame or timestamp;
- visible cause;
- one concrete fix;
- severity;
- regression checks to rerun.

Fix the cause, not the symptom. Do not add effects to disguise weak art direction. Do not repair by globally increasing motion, contrast, glow, grain or scale.

## Learning from critique

Only extract a candidate lesson when:
- the observation is concrete and tied to a render;
- the proposed action is small enough to test;
- the lesson's scope is explicit (project, brand or general craft);
- baseline and candidate are compared on the same brief;
- a human reviewer confirms the result.

A score is not itself a lesson. A high score from one film does not prove a reusable technique.

## Release decision

Technical gates are necessary but not sufficient. Keep the existing blind benchmark protocol: a human watches all candidates with sound, the arm labels remain hidden until the choice is recorded, and the result is unblinded only afterwards. Never claim a new system is visually superior based only on self-scores, typechecks or smoke renders.
