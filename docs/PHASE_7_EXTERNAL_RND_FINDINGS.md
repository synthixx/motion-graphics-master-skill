# Phase 7 — External source-level R&D findings

Date: 2027-01-01

This phase inspected implementation files and authoring/evaluation documentation, not just repository landing pages. The goal was to extract transferable motion-design craft and validation practices without importing another project's architecture, editor workflow or hidden assumptions.

## Sources inspected

### [affaan-m/ECC](https://github.com/affaan-m/ECC) — MIT

Inspected the benchmark-methodology and agent-introspection-debugging skills, plus the repository licence.

**Transferable process ideas:** evidence for every score; stable rubric anchors; avoid misleading composite scores; calibrate reviewers across candidates; capture failure state before retry; classify root cause; make the smallest reversible recovery; report evidence and remaining blockers.

**Not adopted:** general coding-agent configuration, hooks, MCP wiring, tool policies or unrelated developer skills. ECC is not a motion-design engine and its large star count is not evidence of visual quality.

### [Pixerate/Flair](https://github.com/Pixerate/flair) — MIT

Inspected shader-authoring documentation, vector motion guidance, shader evaluation methodology, frame metrics and judge rubric.

**Transferable craft:** aspect-correct geometric coordinates, derivative-based antialiasing, highlight compression, banding control, periodic loop construction, true overlay alpha, idle states for missing audio input, cost-aware shader authoring.

**Transferable evaluation:** evaluate rendered frames, not descriptions; test the actual effect contract; separate compile/render validity from visual quality; use multiple samples; beware model self-grading bias; preserve the evidence and variance.

**Not adopted:** Flair runtime, effect catalog, its UI/editor, controls format or package dependencies. No source code was copied.

### [igorls/motion-graphics](https://github.com/igorls/motion-graphics) — MIT

Inspected its Three.js stage, procedural surface shader, typography layout and deterministic instancing source.

**Transferable craft:** motivated camera/lens choices, coherent key/fill/environment lighting, physical material briefs, seeded procedural texture, meaningful particle formations, measured glyph spacing and absolute-time animation.

**Not adopted:** its renderer or scene architecture. The guide contains original summaries; no source code was copied.

### [kiselas/every-frame-is-code](https://github.com/kiselas/every-frame-is-code)

Inspected motion easing, visual-style, Three.js and motion-review chapters.

**Transferable craft:** distinguish continuous motion from authored beats; use motion as a cause/effect relationship; review full-speed playback and boundary frames separately; record source location, timecode, impact and smallest repair; profile export cost separately from encoded playback smoothness.

**Not adopted:** its template project, editor/studio features or any unrelated production pipeline.

## Resulting changes

- Expanded `references/motion-craft.md` with 3D worldbuilding and shader craft, including deterministic evaluation and delivery-size checks.
- Expanded `benchmark/README.md` with independent score anchors, evidence capture, reviewer calibration and contained failure diagnosis.
- Added benchmark briefs 12–14 to test shader optics, procedural material worlds and large-scale formation choreography.

## Guardrails

- No new runtime dependency was introduced by this R&D phase.
- No existing renderer, `storymotion/`, templates or production workflow was replaced.
- No visual-quality improvement is claimed from documentation alone.
- A craft rule is not promoted to universal guidance without human review and baseline/candidate evidence on at least two independent briefs.
- Code reuse from MIT repositories would require retaining the applicable copyright and licence notice in the relevant distribution; these changes are original written guidance, not copied code.
