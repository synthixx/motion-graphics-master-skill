# V3 build status

## Implemented in this branch
- Director and pipeline contract with bounded specialist responsibilities.
- Five-route creative-intelligence framework and weighted scoring guidance.
- Visual Bible contract and eight visual-world systems.
- Deterministic 2D/2.5D Remotion staging primitives in `assets/kit/worlds.tsx`.
- Asset provenance and sound-bus policies.
- Machine-readable studio project schema.
- Project, storyboard-beat and critic-report validators with selfchecks.
- Root SKILL.md workflow integration and README status notes.
- CI updated to compile and selfcheck the new Python validators.

## Not yet proven / not included
- The TSX world kit has not been typechecked or rendered in the actual Remotion project.
- No full multi-agent orchestration runner has been implemented; the Director contract is the orchestration specification.
- True 3D hero scene integration remains deferred pending a pinned Remotion package matrix and render fixture.
- Semantic correspondence still requires actual frame inspection; the beat validator checks declared timing and claims, not whether the image depicts the right meaning.
- Audio ducking, mix automation and final loudness measurements are not automated by this branch.
- No topic/script/user-voice end-to-end MP4 regression suite or blind critic benchmark has passed.

## Release gate
Do not merge as a finished V3 release unless CI passes and the TSX kit is typechecked/rendered, three input modes produce real MP4 fixtures, semantic frame review is recorded, sound measurements are real, asset rights are resolved, and the independent critic meets the stated bar.
