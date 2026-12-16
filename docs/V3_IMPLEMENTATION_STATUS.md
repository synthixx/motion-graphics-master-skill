# V3 build status

## Implemented and merged to main
- Director and pipeline contract with bounded specialist responsibilities.
- Five-route creative-intelligence framework and weighted scoring guidance.
- Visual Bible contract and eight visual-world systems.
- Deterministic 2D/2.5D Remotion staging primitives in `assets/kit/worlds.tsx`.
- Asset provenance and sound-bus policies.
- Machine-readable studio project schema.
- Project, storyboard-beat and critic-report validators with selfchecks.
- Root SKILL.md workflow integration and README status notes.
- CI compiles and selfchecks the Python validators and runs a pinned Remotion 4.0.550 fixture.
- `assets/kit/worlds.tsx` passes TypeScript typechecking in that fixture.
- All eight exported world components are exercised by a real 90-frame (3-second) H.264 Remotion render at quarter scale; CI confirms the MP4 exists and ffprobe can inspect its metadata.

## Not yet proven / not included
- The new profiler and scene-design validator are present on the feature branch; their selfchecks still need to be wired into CI and run before merge.
- The TSX world kit is typechecked and rendered in an isolated pinned Remotion fixture. It has not yet been integrated into a full production film or visually benchmarked for creative quality.
- No full multi-agent orchestration runner has been implemented; the Director contract is the orchestration specification.
- True 3D hero scene integration remains deferred pending a pinned Remotion package matrix and render fixture.
- Semantic correspondence still requires actual frame inspection; the beat validator checks declared timing and claims, not whether the image depicts the right meaning.
- Audio ducking, mix automation and final loudness measurements are not automated by this branch.
- No topic/script/user-voice end-to-end MP4 regression suite or blind critic benchmark has passed.

## Release gate
Do not merge as a finished V3 release unless CI passes and the TSX kit is typechecked/rendered, three input modes produce real MP4 fixtures, semantic frame review is recorded, sound measurements are real, asset rights are resolved, and the independent critic meets the stated bar.
