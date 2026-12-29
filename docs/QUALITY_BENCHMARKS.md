# Quality benchmarks and honest release gates

A successful script exit is not proof that a film is good. Mechanical validation and creative review remain separate.

## Verified foundation in the current repository

- 30 registered Remotion motion components in `assets/kit/moves/`.
- 50 semantic creative blueprints across 14 families in `references/creative-patterns.json`; these are idea mechanisms, not additional prebuilt components.
- 14 contrast-checked themes in `assets/kit/themes.json`.
- Eight deterministic visual-world systems in `assets/kit/worlds.tsx`.
- Structured visual-plan schema/compiler, frame evaluator and renderer.
- An ordered 11-stage production ledger with evidence requirements, dependency guards, approval blocks, invalidation history and safe resume.
- Reference-study, storyboard, project, critic, voice, sound, motion and render validators.
- Pinned Remotion CI fixture, 90-frame smoke render, object-level visual-plan render, 35-second light-first vertical
  visual benchmark, ffprobe inspection and resumable chunk/cache integration tests.
- Optional manual audiovisual benchmark: Kokoro English narration, faster-whisper word alignment, generated test-only
  music/SFX beds, timed captions, final loudness/true-peak checks and an uploaded MP4 artifact.

These are checked-in inventory counts, not proof that every combination has been blind-reviewed or is production-ready.

## Quality dimensions

| Dimension | Human review | Mechanical evidence |
|---|---|---|
| Story comprehension | Does each shot communicate the beat, not just a keyword? | Beat map and storyboard claims |
| Visual originality | Do important beats explore different concepts? | Visual Bible and rejected alternatives |
| Design craft | Silhouette, hierarchy, material, light, depth, negative space and phone readability | Theme/plan validators and stills |
| Motion purpose | Does movement reveal, explain, compare or direct attention? | Motion spec and motion checks |
| Continuity | Coherent world, motivated transitions, no accidental jumps | Storyboard and full-speed review |
| Sound | Dialogue clarity, restrained music, event-specific SFX, measured master | `mix_check.py`, `sound_check.py`, `sync_check.py` |
| Technical output | Codec, dimensions, FPS, duration, streams and valid file | Remotion, ffprobe, `qa_check.py` |
| Rights | Traceable source/licence for external assets | Provenance manifest and media checks |

## Release gates

1. Package metadata, license and installation docs exist.
2. Installer selfcheck passes; existing installs are not silently overwritten; `legacy/storymotion/` is excluded.
3. Python compilation, selfchecks, schemas, examples and Remotion typecheck pass.
4. Smoke and golden benchmark MP4s exist and ffprobe can inspect them.
5. Chunk cache reuses verified work and invalidates changed inputs.
6. Contact sheet, hero frames and full-speed playback are reviewed; pixel change is not semantic proof.
7. Voice, music and SFX are inspected and the final mix is measured; missing checks are `NOT_RUN`, not PASS.
8. External asset rights are resolved.
9. Release notes disclose which gates passed, failed or were not run.

## Known limits

- The default CI golden vertical benchmark is visual-only. A separate manual workflow exercises English Kokoro narration,
  word alignment, audio routing, test-only soundtrack/SFX and measured mix; it is not a blind human quality review.
- Validators check declared structure and measurable signals; they do not independently understand story meaning or judge taste.
- Full topic/script/user-voice regression films and a blind three-arm creative comparison are not release-proven.
- Urdu/Hindi speech recognition, general true-3D authoring, automatic semantic vision verification and fully autonomous
  multi-agent orchestration are not claimed complete.
- Live end-to-end host tests for Codex, Gemini CLI and Cursor remain outstanding.

## Benchmark policy

Compare `none`, `old` and `new` using the same model, effort, voice and brief. Keep films blind until a human
reviewer selects a winner. A new version replaces the old one only if it wins at least two of three briefs and never
loses to the no-skill baseline. Record reasons in `taste/verdicts.md`; do not optimize component count over film quality.
