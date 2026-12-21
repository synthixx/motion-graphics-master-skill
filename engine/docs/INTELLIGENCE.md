# Intelligence layer: audit, gap analysis, status (engine 3.5)
Principle (from the Video Intelligence blueprint): keep the engine, upgrade the intelligence around it. No own model, no training, no provider lock-in. Any capable model (Claude, GPT, Gemini, Qwen, local) drives the same CLI.

## Status vs blueprint (engine 3.6)
| Blueprint item | State |
|---|---|
| Engine (render, TTS, align, cache) | untouched |
| Agent loop (understand, plan, act, observe, evaluate, finish) | `agent/loop.mjs`: budgets (steps, time, renders), cancel, pause/resume, approvals, persistence in `<project>/.agent/`, resume after restart (interrupted calls are reported, never blindly repeated), repeated-failure stop |
| Provider adapters | `agent/providers.mjs`: Anthropic and OpenAI-compatible (OpenAI, Gemini, Qwen, Ollama, LM Studio, vLLM). Streaming, tool calls, images, retries on 429/5xx, clear auth/rate/unsupported errors. Tested against local fake servers only |
| Capability metadata and routing | per-model caps (tools, vision, context); cheapest capable model for reviews; configured fallback on rate/outage; vision falls back to a vision model or is reported unavailable. Non-Anthropic caps are editable assumptions |
| Context intelligence | system = base + 350-word card + skill catalogue + project brief + prefs; tool results truncated; old results trimmed to stay under 60% of the model context; every step logged to `.agent/context-log.jsonl` |
| Skills | 5 versioned skills, catalogue always visible, full text via `load_skill` |
| Tools | read_project, search_script, apply_template, edit_video (validated structured ops), check, render, inspect, review_frames, delegate_review, fetch_assets, history/restore_checkpoint, update_plan, ask_user, finish. Project-scoped; checkpoints before edits; network and final render need approval |
| Output inspection + revision loop | `inspect` (technical) + `review_frames` (vision model labels findings technical / objective-mismatch / preference) + independent `delegate_review` specialist; budgets stop endless revisions |
| Live Studio | `/live`: dark UI. Plan, activity feed (status, tool calls, results), preview that updates only on real render artifacts (draft/final/stale/failed), real render progress and fps, quality panel, model and usage panel (tokens only when the provider reports them; cost only if you enter prices), approval cards, models dialog |
| Project memory | `.history` snapshots, `.agent/decisions.jsonl` with state flags (generated / rendered / evaluated / approved=false), opt-in `dataset` export |
| Benchmark | `agent/bench.mjs`: 5 fixed cases, measures finished / check / inspect / steps / time / tokens |

## Honest limits
- No real provider key was available here: adapters are tested with local fake servers that mimic the OpenAI and Anthropic streaming formats, and the loop with a scripted Demo model. First real run on your PC may need small fixes (model names, Gemini/Qwen quirks).
- The Demo model is scripted, not AI. Benchmark numbers for it only prove the harness and engine are reliable.
- Quality improvement over previous workflow is NOT measured; needs the benchmark run per real model plus your ratings.
- Preview is draft-level at milestones (a render finishes), not frame-by-frame streaming. Segment-level partial render is not built.
- review_frames quality depends on the vision model; technical `inspect` cannot judge visuals.
- Specialist agent is one read-only reviewer; no parallel specialists.
- Skills cannot be auto-rewritten by the model (by design); versioning is manual.
- Windows, Electron, long final renders: still untested on real hardware.

## How to use
1. Studio -> Live AI. Models -> paste a key (or set ANTHROPIC_API_KEY / OPENAI_API_KEY / GEMINI_API_KEY) and the model name. Local: start Ollama or LM Studio, set the model name.
2. Pick the project, describe the video, Start. Watch plan, activity and preview. Pause/Cancel anytime; the final render asks for approval.
3. Headless: `node cinema/cli.mjs agent <dir> --goal "..." --model <id>`; compare models: `node agent/bench.mjs --model <id>`.
