# Motion Graphics Master v2 — implementation status

This document tracks the supplied v2 brief against shipped code. A planned capability is not marked complete until its implementation and tests exist.

## Phase gates

| Phase | Scope | Gate |
|---|---|---|
| 1 — Voice + router | Four-mode routing, topic/script voice generation, voice alignment, resumable render | Topic, script and user-voice fixtures pass; TTS is real, word timings validated, restart resumes completed chunks |
| 2 — Spoken = seen | Beat extraction, explicit plan claims, measured beat QA | Every retained key beat has a planned visual cue and render evidence within ±3 frames |
| 3 — Studio library | Reusable device components, depth world, style packs, brand kit, asset intake | Components typecheck and have gallery proof; style pack and asset contracts validate |
| 4 — Autonomy + release | Director stages, specialist briefs, critic loop, deliverables and regression examples | Three reference inputs pass; blind critic average ≥8 with no criterion below 7; v2.0 release notes and license audit complete |

## Implemented and merged to main

Implemented:
- `scripts/route.py`: deterministic four-mode input router and format/length inference.
- `scripts/voice.py`: local Kokoro English synthesis (`am_liam` default), line pauses, loudness normalization and automatic handoff to alignment/voice checks. It creates nested WAV/alignment output directories and removes temporary raw audio on failure. Requires local Kokoro weights/package; no model weights are bundled.
- `scripts/align.py`: faster-whisper word timestamps, optional energy-onset snapping and script spelling correction.
- `scripts/beat_map.py`: conservative candidate key-beat extraction and explicit plan-claim checker.
- `scripts/render.py`: chunked Remotion render; composition metadata is resolved through Remotion's `bundle()` / `selectComposition()` APIs; source/assets/config-aware fingerprints invalidate stale chunks; cached chunks and final MP4 are ffprobe-validated.
- Remotion integration CI renders a real 90-frame composition in three chunks, reruns to verify cache reuse, changes a project input to verify invalidation, and validates the concatenated MP4.
- `scripts/qa_check.py`: ffprobe metadata checks and optional pixel-change sampling around beat frames.
- `references/director.md` and five specialist briefs.
- Four light-first style-pack JSON files.
- `voice_check.py` glitch detector selfcheck is included in CI.

Not yet implemented/verified:
- Runtime Kokoro synthesis and forced alignment on the three regression fixtures; scripts compile/selfcheck but real model execution with local model weights has not been run.
- Exact script-to-transcript spelling matching and Roman Urdu/Urdu language validation.
- Semantic proof that the correct visual event appears at every key word (pixel change is only a proxy).
- The full tested ~35-device component library, true 3D hero integration, split/cutout pipeline, measured mix/ducking and critic orchestration.
- Audio continuity across a real narration-heavy multi-chunk render.
- Full-size renders and blind critic benchmark across topic/script/voice examples.

## Model and license policy

Do not mirror ONNX weights or voice files into a public GitHub release until upstream redistribution terms, model/voice asset licences, GitHub release size and checksum provenance are verified. Prefer user-provided local cache or a documented fetch step with pinned SHA-256. No generated real-person face or fake real-product screenshot is allowed.
