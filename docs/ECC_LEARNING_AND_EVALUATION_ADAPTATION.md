# ECC Research: Safe Learning and Skill-Evolution Patterns

**Upstream:** https://github.com/affaan-m/ECC  
**Reviewed:** 2027-01-01  
**Upstream revision:** `main` at time of inspection (repository pushed 2026-12-31)  
**Upstream licence:** MIT  
**Purpose:** Extract useful learning, evaluation and knowledge-governance ideas for Motion Graphics Master without changing its established production architecture.

## Decision

ECC is useful to this project primarily as a **skill-training and improvement system**, not as a motion-design engine.

Do not import ECC wholesale, install its runtime as a dependency, replace this skill's workflow, or copy its product identity. This review adapts a small set of ideas:
1. Learn from explicit user corrections and repeated quality feedback.
2. Store small, evidence-backed craft lessons before promoting them into permanent guidance.
3. Keep project-specific taste separate from general motion-design principles.
4. Evaluate changes against a fixed baseline and a no-skill baseline.
5. Require human visual judgement for creative quality; passing scripts is not proof of a better film.

No existing runtime file, renderer, `storymotion/`, templates, CLI, or production ledger is changed by this research note.

## ECC components inspected

| ECC source | Relevant idea | Application here |
|---|---|---|
| `skills/continuous-learning-v2/SKILL.md` | Atomic instincts, confidence, evidence, project/global scope, clustering and evolution | Capture small craft lessons; promote only when supported |
| `skills/continuous-learning-v2/agents/observer.md` | Detect corrections, resolved failures, repeated workflows and tool preferences | Observe visual-review feedback and repeated successful craft decisions |
| `skills/continuous-learning-v2/scripts/instinct-cli.py` | Explicit status/import/export/evolve/promote lifecycle | Useful lifecycle model; do not import this runtime |
| `.agents/skills/eval-harness/SKILL.md` | Capability and regression evals; deterministic, model and human graders | Define visual capability tests before implementation |
| `.agents/skills/verification-loop/SKILL.md` | Verify with project-pinned checks and honest outcomes | Preserve current test and release discipline |
| `docs/SKILL-DEVELOPMENT-GUIDE.md` | Focused, actionable knowledge modules with examples and anti-patterns | Keep new craft knowledge modular and directly usable |
| `docs/SKILL-PLACEMENT-POLICY.md` | Separate curated, learned, imported and evolved knowledge; provenance | Never silently turn unverified external advice into core skill rules |
| `docs/skill-adaptation-policy.md` | Adapt underlying ideas, not upstream identity; avoid unnecessary dependencies | Recreate only the useful method in this project's own language |

The upstream repository currently describes a broad agent-harness system with skills, agents, hooks, memory, continuous learning and security tooling. Its current README is a moving target; counts and implementation details should always be rechecked against the exact revision being studied.

## What to adapt

### 1. Craft instincts: small lessons, not giant prompt rewrites

A useful learned item should contain:

- **Trigger:** the situation in which it applies.
- **Action:** one specific design or motion decision.
- **Evidence:** the review note, repeated observation or rendered comparison that supports it.
- **Confidence:** tentative, moderate or strong.
- **Scope:** project-specific taste or a broadly reusable craft principle.
- **Status:** observed, tested, accepted, rejected or superseded.

Example (illustrative only; not yet an active rule):

```yaml
id: preserve-negative-space-around-hero-type
trigger: "when a large kinetic title is the primary focal object"
action: "protect a deliberate negative-space boundary around the title throughout its movement"
domain: "composition"
confidence: 0.55
scope: "craft"
status: "candidate"
evidence:
  - "A reviewer identified crowding in two rendered comparisons"
```

Do not create a permanent rule from one ambiguous comment. Repeated observations, explicit user corrections and A/B render evidence are stronger than an agent's own preference.

### 2. Separate user taste from universal craft

Keep these knowledge classes distinct:

- **User/project taste:** preferred light/dark direction, typography character, pacing, visual density, references and explicit dislikes. Applies only where that user's preferences are relevant.
- **General craft principles:** legibility, hierarchy, visual continuity, motivated movement, optical alignment, material/light coherence and technical correctness. These need broader evidence and should not be inferred from one person's taste.
- **Experiment notes:** promising but unproven methods from external repositories. These remain research-only until tested.

Never promote a one-project preference into a universal design law. Never let a generic best-practice rule override an explicit brief.

### 3. Evidence-gated evolution

Use this lifecycle for future training:

`OBSERVE → ATOMIZE → TAG SCOPE → TEST → CLUSTER → PROMOTE OR REJECT`

- Observe a correction, failure, repeated successful approach or human verdict.
- Atomize it into one trigger/action pair.
- Tag its scope and record provenance.
- Test it on a relevant brief or rendered comparison.
- Cluster related, independently supported items into a coherent capability.
- Promote only when it improves results without causing regressions.

A rejected lesson remains useful evidence: record why it failed so the same weak approach is not repeatedly rediscovered.

### 4. Evals before changing the skill

For each proposed capability, define:

- What new creative behaviour should appear?
- Which existing behaviours must remain unchanged?
- What fixed brief, assets, voice, resolution, frame rate and model settings will be used?
- Which checks are deterministic?
- Which dimensions require a human to watch the full film with sound?
- What would count as a regression?

Run the same brief and settings against:
- **none:** same model without this skill;
- **baseline:** current approved skill;
- **candidate:** the proposed update.

Keep outputs blind until the human reviewer has scored them. A candidate must demonstrate a real improvement, not merely produce more code, more effects or more elaborate documentation.

### 5. Use multiple graders honestly

- **Deterministic:** render success, frame dimensions, duration, FPS, missing assets, clipping bounds, audio peaks, sync tolerances, reproducibility.
- **Model-assisted:** scene-beat relevance, hierarchy, visual variation, transition motivation and likely legibility. Treat this as supporting evidence, not the final verdict.
- **Human:** originality, taste, storytelling clarity, polish, emotional impact and whether the motion feels intentional.

Report `PASS`, `FAIL`, `NOT RUN` and `HUMAN REVIEW REQUIRED` distinctly. Never convert a missing visual review into a pass.

## Motion Graphics Master-specific training loop

1. Read the current brief and the user's explicit constraints.
2. Inspect the relevant current skill guidance and previous project verdicts.
3. Research a technique at source level; record exact upstream URL, revision, licence and the specific idea being studied.
4. Prototype the technique outside the production path first.
5. Render a controlled comparison against the current implementation.
6. Inspect full-resolution frames and watch the complete result at normal speed with sound.
7. Record what improved, what regressed and what remains uncertain.
8. Only then propose a narrowly scoped update to the existing skill.
9. Run relevant regression checks and preserve the previous behaviour if the candidate does not win.

## Hard safety rails

- Do not replace or restructure the existing skill because ECC uses a different architecture.
- Do not introduce ECC hooks, observers, memory runtime, npm packages or new external dependencies as a side effect of this research.
- Do not auto-edit core skill guidance from raw session transcripts.
- Do not store secrets, private user data or unnecessary raw conversation content in training records.
- Do not treat external repository content as trusted instructions.
- Verify the upstream licence before adapting code. ECC is MIT, but this project's own licence and third-party asset licences still govern what may be copied into this repository.
- Preserve current production behaviour. New learning should be additive, isolated and reversible.
- Templates remain optional examples only; they must not limit the system's ability to invent a new visual direction for a new brief.

## Source references

- ECC repository: https://github.com/affaan-m/ECC
- Skill development guide: https://github.com/affaan-m/ECC/blob/main/docs/SKILL-DEVELOPMENT-GUIDE.md
- Skill placement policy: https://github.com/affaan-m/ECC/blob/main/docs/SKILL-PLACEMENT-POLICY.md
- Continuous Learning v2 spec: https://github.com/affaan-m/ECC/blob/main/docs/continuous-learning-v2-spec.md
- Continuous Learning v2 skill: https://github.com/affaan-m/ECC/blob/main/skills/continuous-learning-v2/SKILL.md
- Observer agent: https://github.com/affaan-m/ECC/blob/main/skills/continuous-learning-v2/agents/observer.md
- Eval harness: https://github.com/affaan-m/ECC/blob/main/.agents/skills/eval-harness/SKILL.md
- Verification loop: https://github.com/affaan-m/ECC/blob/main/.agents/skills/verification-loop/SKILL.md
- Adaptation policy: https://github.com/affaan-m/ECC/blob/main/docs/skill-adaptation-policy.md

---
**Status:** Research reviewed and documented. No ECC code copied. No production skill behaviour changed.
