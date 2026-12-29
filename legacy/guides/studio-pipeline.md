# Studio pipeline: the tools behind each loop step

SKILL.md is one loop (steps 0–9). This file holds the detail of the structured studio tools that the loop names. It
was SKILL.md's V2, V3 and V4 overlays, kept here in their own words. Read the section that a loop step points to.
Precedence is stated once: `plan.md` is the storyboard every film has (`plan_check.py`). When a production uses the
studio manifest or the compiled renderer, `studio-project.json` and `visual-plan.json` are its machine-readable form,
and they must agree with `plan.md`. They do not replace it.

## 0. Orchestration, references and the stage ledger (step 0)

Before creating or resuming a project, read `legacy/guides/production-orchestration.md`. Also read `legacy/guides/REFERENCE_TO_MOTION.md` when references, visual style or shot design matter; validate completed timestamped annotations and generate a reusable visual grammar with `python S/scripts/reference_grammar.py <profile.json> --summary-out <grammar.json> --markdown-out <STYLE_GRAMMAR.md>`. Run `python S/scripts/film_lint.py <project>` on visible film copy; resolve every FAIL; a WARN needs its reason written in NOTE.md. This linter is a mechanical guard, never a creative-quality approval. Keep the ordered `production_stages` ledger in `studio-project.json`: run `python S/scripts/pipeline_state.py init studio-project.json` for older projects, then use `next`, `set`, `check`, and `invalidate` after each stage or upstream change. Record real evidence, explicitly explain `not_run` stages, resume from the first unfinished stage, and never mark final delivery passed before user approval.

## 1. Route, voice and beats (step 0 and 2)

For every new request, first run `python S/scripts/route.py` with the one primary input. Read
`legacy/guides/director.md` and follow its ten stages. The user's input wins: supplied voice owns timing;
a supplied script is preserved word-for-word; optional script alongside voice corrects display spelling only.
Topic-only work may be drafted and researched automatically; after the script exists, run `python S/scripts/voice.py script.txt --voice am_liam` to synthesize and align. This requires Kokoro, faster-whisper, soundfile, numpy and ffmpeg locally. Do not invent a voice file or timestamps.
For supplied voice files, run `python S/scripts/align.py vo.wav --script script.txt -o words.json` (omit `--script` if none). If local Kokoro/TTS or alignment is unavailable, report the exact missing capability and produce only a
clearly labelled animatic/plan, never a fake finished voice.

After real `words.json` exists, run:
```bash
python S/scripts/beat_map.py words.json --fps 30 -o beats.json
python S/scripts/beat_map.py words.json --fps 30 -o beats.json --check-plan plan.md
```
Review candidates: names, numbers, objects, change actions and contrast words. The checker is intentionally
conservative and can flag false positives; add `Ignore: <word> — <reason>` to the plan only when it is not
a meaningful spoken beat. Pixel change is not proof of semantic correctness: inspect the actual shot and
verify the right object/action, not merely that something moved.

Use `legacy/guides/agents/*.md` for narrow specialist briefs. The Director alone owns `plan.md` and
`src/Film.tsx`. Choose a style pack from `styles/*.json` by topic mood and audience; default to a light
palette unless the story or user explicitly calls for a darker look. Brand kit values override the pack.

For final delivery, use `python S/scripts/render.py --composition Main --out out/final.mp4` from the
Remotion project when chunk-resume is useful. It requires the Remotion CLI and ffmpeg. Run
`python S/scripts/qa_check.py out/final.mp4 --beats beats.json` for metadata and pixel-change evidence,
then the existing visual, sync, smoothness and sound checkers. A pixel-change pass never replaces visual QA.
Attach `captions.srt` and a thumbnail only when actually generated.

Implementation status and phase gates: `docs/V2_IMPLEMENTATION_STATUS.md`. Do not describe the full v2
vision as shipped until all four phase gates pass on topic, script and user-voice fixtures.

## 2. Studio contracts: concept routes, Visual Bible, manifest, rights, critic (steps 3, 5, 7, 8)

For new films, use `legacy/guides/director.md` as the production order. Before writing scene code:
1. Read `legacy/guides/creative-intelligence.md`; create five distinct concept routes, score each, select one and record at least two rejected routes.
2. Read `legacy/guides/visual-worlds.md`; lock palette, type, materials, lighting, camera, depth, motion personality, ground, captions and transitions.
3. Read `legacy/guides/visual-worlds.md`; select 2D, 2.5D or selected 3D per scene. Use `assets/kit/worlds.tsx` for deterministic 2D/2.5D staging foundations. Do not add a 3D dependency without matching Remotion versions and a verified render fixture.
4. Create a machine-readable `studio-project.json` following `schemas/studio-project.schema.json`. The manifest is the source of truth; the human-readable plan is its production view.
5. Map every retained key beat to a timed storyboard event and run:
```bash
python S/scripts/studio_check.py studio-project.json
python S/scripts/storyboard_check.py beats.json studio-project.json --tolerance 3
```
6. Track every external asset's source and licence using `legacy/guides/asset-factory.md`. Unknown rights block public/commercial delivery.
7. Design voice, music and SFX as separate buses using `references/sound.md`. Measure the final rendered master; never claim target compliance without measurements.
8. Inspect the actual draft render using `legacy/guides/critic.md`. Pixel difference is not semantic proof. Record critic scores and frame/time evidence in a report, then run:
```bash
python S/scripts/critic_check.py critic-report.json
```
The critic report must identify the actual render and timestamp/frame evidence. Average ≥8 and no category below 7 is a release target, not an assumed result. Maximum two repair rounds; after that stop and disclose.

V3 tooling validates project contracts and QA declarations. It does not itself generate a finished film, understand semantics from keywords, or run a critic without an actual render and evidence. Do not mark a QA gate PASS unless that check was performed.

## 3. Design-to-motion compiler: visual-plan.json → motion-timeline.json (steps 3 and 6)

V4 turns the visual plan into a structured design and object-level animation contract. The Director still owns meaning, concept selection, final scene code and QA decisions; validators do not understand natural language or judge beauty.

Before scene code:
1. Read `legacy/guides/visual-compilation.md`, `legacy/guides/motion-choreography.md` and `legacy/guides/reference-lab.md`.
2. For supplied reference videos, run `python S/scripts/reference_lab.py ref.mp4 -o study/<name> --sample-fps 10 --flow-every 3`. For short hero passages, sample source FPS with `--max-frames`; use `--no-flow` for dense samples on slower machines. Keep source footage and extracted frames private. Flow and scene-change outputs are review signals, never verified camera/object identities.
3. Break the script into semantic beats by meaning, actions, entities, contrast and emotional intent. Do not equate one sentence with one shot. Preserve supplied wording and use actual voice timing when available.
4. Explore several genuinely different visual concepts for important beats. Read `references/creative-patterns.json` and shortlist at least three mechanisms from two or more families for each key beat. Adapt the chosen idea to this film's Visual Bible; the catalog is a source of concepts, not a set of fixed templates or prebuilt components. Record `creative_pattern_id` and `creative_pattern_reason` in the scene object, or use `custom` when a better original idea exists. Select for meaning, clarity, originality, continuity and feasibility; record why rejected alternatives are weaker. Never default to a template, card, icon or literal text label when a designed object or visual mechanism explains the idea better.
5. Create `visual-plan.json` using `schemas/visual-plan.schema.json` and `examples/visual-plan.example.json`. Design each scene before animating it: focal hierarchy, silhouette, construction/geometry, materials, surface details, lighting response, depth, negative space and camera intent. Describe the object itself, not merely what it represents.
5a. Add a concrete `design.render` descriptor to every visible object using `legacy/guides/visual-rendering.md`. Choose the closest supported construction (`paper-sheet`, `glass-panel`, `metallic-orb`, `route-line`, `editorial-type`, `device-frame`, `data-bars`, `process-node` or `image-cutout`); do not treat prose-only geometry notes as a renderable asset. The descriptor must agree with the designed silhouette, material and role.
6. Give every meaningful object an initial state and separate property tracks. Specify position, rotation, scale, opacity, focus/material/shadow channels as needed. Choreograph meaningful actions with anticipation, primary action, follow-through, secondary motion, settle, hold and/or exit; do not force every phase into every move.
7. Specify camera tracks independently from object tracks. Screen-space text/UI and world-space objects must remain in their intended coordinate systems. Plan transition continuity across both sides of a seam.
8. Map sound events to visual actions. A sound effect needs a physical, UI or emotional reason; do not add a generic whoosh to every entrance.
9. Validate and compile before implementation:

```bash
python S/scripts/visual_compile.py visual-plan.json --validate
python S/scripts/visual_compile.py visual-plan.json --compile -o motion-timeline.json
```

Use `assets/kit/visual-plan-player.ts` to evaluate the compiled timeline at each Remotion frame. It resolves active scenes, object property state, independent camera tracks and frame-aligned sound events. Then use `assets/kit/visual-plan-renderer.tsx` to render the evaluated objects; call `assertRenderableVisualPlan()` before rendering so missing/unknown construction recipes fail early. Use `assets/kit/motion-spec.ts` for typed scalar/vector/colour tracks and cubic Bezier path primitives. The compiler currently validates semantic coverage and structured design/motion data; it does not generate arbitrary meshes, understand the script, or prove the rendered image is correct. Inspect the actual design frames, full-speed motion and sound after rendering. If a track type is unsupported, extend the typed contract and add a fixture before claiming it works.

Keep the rendering ladder: Remotion 2D for typography/UI/data, 2.5D for spatial worlds, and true 3D only behind a pinned package matrix and actual render fixture. Do not add or upgrade `@remotion/three` or other renderer dependencies blindly. V4 build status, remaining gates and implementation roadmap: `docs/V4_MASTER_BUILD.md`; run the real-world acceptance suite in `docs/V4_USER_TEST_PROTOCOL.md` before claiming production readiness. The earlier design rationale remains in `docs/V4_AUTONOMOUS_MOTION_DESIGN.md`.
