# Motion Graphics Master — Autonomous Creative Studio (V3 build)

**Status:** architecture, project contract, deterministic 2D/2.5D staging foundations and validation tooling are merged to `main`. The world kit now passes a pinned Remotion typecheck and real MP4 smoke render, but this is not a claim of full topic-to-MP4 autonomy. See [the implementation status](V3_IMPLEMENTATION_STATUS.md).

## What changes
V2 added input routing, local English voice generation, word alignment, beat candidates, chunk-render foundation and draft QA. V3 adds a creative decision layer and machine-readable project contract so a film is designed as a coherent visual world rather than a list of effects.

## Production stages
Intake → research → story → voice → alignment → beat intelligence → five creative routes → Visual Bible → storyboard/animatic → asset factory → scene construction → sound design → draft render → semantic/taste critique → up to two repair rounds → final delivery.

## New contracts
- `studio-project.schema.json`: project-level manifest contract.
- `studio_check.py`: validates creative routes, Visual Bible, shot and asset provenance, audio targets and QA declarations.
- `storyboard_check.py`: checks that retained key beats are claimed by timed storyboard events within a configurable frame tolerance.
- `critic_check.py`: computes rubric status and repair/stop decisions from actual recorded scores.
- `references/*.md`: director, creative intelligence, visual worlds, visual bible, asset factory, sound and semantic QA policies.

## Visual engine
The renderer remains Remotion. Use 2D for exact typography/diagrams, 2.5D for spatial continuity and selected true-3D shots for hero moments. Eight scene systems describe the staging vocabulary: Object Theatre, Miniature Worlds, Cinematic Environments, Character Stage, Product Theatre, Data Theatre, Process Worlds and Kinetic Editorial. Keep a deterministic 2D fallback and avoid adding heavyweight dependencies until a real reference shot proves the benefit.

## Explicit non-goals for this stage
- No claim of fully autonomous multi-agent orchestration merely because specialist briefs exist.
- No claim of semantic understanding from keyword extraction or pixel difference.
- No public redistribution of model weights or third-party assets without a verified licence.
- No automatic 3D scene generation until the project has a tested render fixture and a matching Remotion package matrix.

## Release gates
A V3 release requires: schema-valid project manifest; all key beats claimed and frame-aligned; asset rights resolved; real render and sound measurements; semantic frame review; independent critic average ≥8/10 with no category below 7; and regression fixtures for topic, supplied script and user voice. Current branch tooling validates the manifest and score/beat contracts; it does not itself create or judge a finished film.
