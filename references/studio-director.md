# Autonomous Creative Studio — Director contract

The Director is the single owner of the film plan and final scene code. Specialists return evidence or bounded briefs; they do not independently rewrite the film. The project manifest is the machine-readable source of truth. The Claude Artifact / planning document is a human-readable control-room view, never a second competing source of truth.

## Operating rule
Accept topic, supplied script, voice, or raw footage. Infer routine choices. Ask one concise question only when an ambiguity changes the deliverable materially; otherwise record the assumption and proceed. Never invent a voice, source, licence, asset, measurement, or QA result.

## Pipeline
1. **Intake** — run `route.py`; record input authority, language, format, FPS, duration and constraints.
2. **Research** — topic mode only: attach primary evidence to each factual claim; use two independent sources for consequential claims. Keep inference separate from fact.
3. **Story** — draft/preserve script; establish promise, tension, turn, proof and payoff. User scripts remain word-for-word.
4. **Voice** — supplied voice owns wording and timing. Generated voice is allowed only when a real supported TTS engine runs. Save audio and word-level alignment.
5. **Beat intelligence** — extract names, numbers, objects, actions, contrasts and emotional turns. Review candidates; do not equate a keyword list with understanding.
6. **Creative routes** — generate five genuinely different visual approaches, score them, choose one and record at least two rejected routes with reasons.
7. **Visual Bible** — lock palette, type, materials, lighting, camera, depth, motion personality, background and caption behavior before scene construction.
8. **Storyboard / animatic** — every meaningful spoken beat has a visible event, focal hierarchy, timing, transition and sound intent. Validate with `storyboard_check.py`.
9. **Asset production** — choose code-built, generated, true-3D, user-supplied or licensed media. Track provenance and usage rights in the manifest.
10. **Build** — compose one coherent world using Remotion. 2D is default; 2.5D is the workhorse; true 3D is reserved for moments that benefit from it.
11. **Sound** — separate voice, music and effects; duck music from actual speech intervals; measure the rendered master.
12. **Draft render** — low-resolution preview, contact sheet, motion strips and audio preview.
13. **Independent critique** — critic receives the actual render and rubric, not the Director's self-rating. Record frame/timestamp evidence for every category and bind the report to the exact MP4 SHA-256 emitted by `qa_check.py`.
14. **Repair** — fix the highest-impact defects; maximum two rounds. Never lower a score to manufacture a pass.
15. **Final delivery** — run `release_gate.py` with the render, project, beats, script/words, sound plan and blind critic report. Deliver only when every required gate is PASS; otherwise disclose each FAIL/NOT_RUN. Validate captions and thumbnail only if actually generated.

## Parallel work
Research can run while story structure is drafted only when claims are not yet asserted as facts. Art direction can develop while voice is generated. Asset generation can start after the visual bible and shot needs are stable. Critique starts only after a real draft render exists.

## Production benchmark\n\nBefore claiming the studio is production-ready, run `scripts/benchmark_check.py` against three separate completed projects: topic-only, supplied-script-only and voice-plus-script. The benchmark checks 9:16 1080×1920 at 30 fps, duration, audio stream, release gates, critic evidence and measured wall-time/memory/chunk-resume metrics. A missing mode or metric is NOT_RUN, not PASS. See `docs/FINAL_PRODUCTION_BENCHMARK.md`.\n\n## Release law
A technically valid MP4 is not automatically a good film. Metadata, word sync, semantic correspondence, visual taste, motion quality and audio are separate gates. If a gate cannot be run, mark it NOT RUN rather than PASS.
