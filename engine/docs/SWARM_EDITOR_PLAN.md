# Swarm Editor plan: what the two reference videos show, and how Synthixx gets the same result
Source: two phone recordings of a laptop screen (720p, no sound, 18-25 s). Everything below is read from the frames. Nothing here is verified by running their software.

## 1. What is actually on screen
**Video A (25 s): real DaVinci Resolve**, project "GO Sound Design". The picture is a silent motion-graphics promo ("GO_01_mute.mp4"). The media pool is a library of ~290+ sound effects named by category (COUNTER_TICKS, UI & CLICKS, WHOOSH, SPARKLE, PAPER & CARDS, POP & CHIME, MAGNET & SNAP, TEXT & TYPING, GLITCH & DIGITAL, PUNCH & IMPACT, SUB & BOOM, RISER). Several coloured, named "agent cursors" move over the media pool list, the timeline and the Equalizer curve at the same time. The counter on screen (2,742 screenshots) is the kind of event that gets "COUNTER_TICKS". Timecode runs 1:00:00 to 1:00:22 in real time: the clip is playback plus cursors, not a speed measurement.
Reading: an AI watches a silent video, picks SFX from a tagged library, places them on the beats/events, and shapes them with EQ, with several agents working in parallel.

**Video B (18 s): a purpose-built editor UI ("shorts" editor)**, vertical 9:16 talking-head reel:
- Media pool (A-roll takes, b-roll, audio), source monitor and program monitor (9:16).
- **Swarm activity** log with timecode, agent id and action, ~40 ops/s: "trimmed 3 frames", "grade: skin protected", "placed b-roll @ 13:28", "caption 'your best performing'", "J-cut audio", "ken burns pass", "punch-in 140%", "ducked music".
- Per-lane agent meters (cuts, b-roll, grade, captions, sfx, mix) and a badge "18 agents live", "editing live, autosaved".
- Timeline lanes: TEXT (captions), SFX, B-ROLL, A-ROLL, GRADE, VOICE, MUSIC, each clip coloured by the agent that placed it; named cursors on the timeline.
- Scopes: waveform, vectorscope, loudness (integrated -14.1 LUFS, voice/music levels).
- Colour panel (lift/gamma/gain, temp/tint/contrast/sat/exposure, LUT with strength 85%), caption style presets (gradient, stagger stack, karaoke), font and colour picker, quick buttons for whoosh/riser/impact and LUT.
- Karaoke-style captions burned into the preview; export dialog "reel_final.mp4, 1080x1920, H.264, 30 fps, captions burned in, 18 agents rendering in parallel" with progress.

**What I cannot tell:** whether B is a working product or a designed concept; whether the cursors are live agents or an overlay; how long the real edit took (no clock is shown). Treat the speed as a goal to beat, not a fact.

## 2. What makes it feel advanced (the actual ideas)
1. **Edits are small operations on one shared timeline** (place, trim, retime, grade, caption), not regenerated files. Each op applies in milliseconds, so the UI updates continuously.
2. **Many lane agents in parallel**, each owning one lane (cuts, b-roll, captions, sfx, grade, mix), so wall time is the slowest lane, not the sum.
3. **The edit is visible while it happens**: op log, coloured clips appearing, named cursors, meters.
4. **Pro-editor trust surface**: scopes, loudness, safe areas, so the user sees quality, not claims.
5. **Parallel export** across many workers.

## 3. What we already have vs the gap
| Needed | Synthixx today |
|---|---|
| Parallel chunk render | yes (farm, chunk cache, workers) |
| Loudness/clipping/black-frame checks | yes (`inspect`) |
| Karaoke captions, brand colours, LUT list, exact word timing | yes (captions, `align.py`, brand-fx LUTs) |
| Agent loop, tools, approvals, live events | yes (3.6) |
| SFX | only synthesised blips, no real library, no semantic placement |
| Real footage tracks (A-roll talking head, b-roll) in the motion engine | no (rawedit pipeline is separate) |
| One shared multi-track timeline model with an op log | no (video.json is scene-based) |
| Parallel lane agents with conflict control | no (one agent) |
| Instant preview without rendering | no (preview = rendered draft) |
| Scopes, colour panel, track UI | no |
Our advantage: for motion-graphics videos we know exactly when every on-screen event happens (cues), so SFX sync can be exact, not guessed from pixels.

## 4. Plan (each phase ships something testable)
**P1 Timeline model + op log (foundation).** `timeline.json`: tracks (text, sfx, b-roll, a-roll, grade, voice, music), clips with start/end/source/params, `rev` counter. Ops: add/trim/move/remove/set, each validated, each logged to `ops.jsonl` with agent id and time. `video.json` scenes compile into the text/graphics track, so nothing existing breaks. Tests: op validation, undo by replaying log, golden examples still render identically.

**P2 Instant live preview.** Studio loads the engine page in an iframe and calls `window.seek(frame)` for playback, so scene/caption/SFX-timing edits appear immediately with no render. Footage tracks play via synced `<video>`. Draft render stays for the final check. Test: edit op -> preview updates < 300 ms (measure it).

**P3 SFX intelligence.** Offline CC0 library with a tag index (category, duration, loudness) built by a script from any folder the user points at (user supplies the pack; Pixabay/Freesound CC0 fetch on the user's PC). Agent `place_sfx` uses engine cues + sentence anchors; auto-EQ/loudness match; ducking under voice. Check: every SFX within 40 ms of its cue, no SFX over speech peak, mix loudness -14 to -16 LUFS. This reproduces Video A.

**P4 Swarm.** Lane agents (cuts, b-roll, captions, sfx, grade, mix) run in parallel; each may write only its own lanes (lane lock) and read the rest; planner agent splits work and merges; conflicts resolved by `rev` check and retry. Small fast model for lane agents, strong model for planner and final review. Live: op log panel, per-lane meters, clips coloured by agent, named cursors drawn from the op stream (cursors only for real ops, not decoration). Test: same project, 1 agent vs 6 lane agents, report wall time and op conflicts.

**P5 Footage editing (Video B).** A-roll import, silence/filler cut, jump cuts with punch-ins, b-roll placement by transcript, face-safe caption placement, J/L cuts, music ducking. Reuse the rawedit pipeline's detectors, expose them as ops. Needs real test footage from the user (I only have synthetic clips here).

**P6 Pro surface.** Scopes (loudness meter, waveform from ffmpeg), colour panel writing grade params + LUT strength, caption preset picker, track UI with agent colours, parallel export dialog with per-worker progress.

**P7 Evaluation.** Fixed benchmark (3 talking-head, 3 motion-graphics, 1 noisy). Metrics: valid rate, sfx sync error, loudness, caption bounds, wall time, op conflicts, then people rate the results. No "better" claim without that table.

## 5. Order and effort (rough)
P1 and P2 first (everything depends on them), then P3 (fastest visible win, matches Video A), then P4, P6, P5. P5 and P7 need the user's real footage and ratings.

## 6. Risks and rules
- Do not copy the reference product's name, logo, exact layout or fonts; copy the functions.
- SFX and LUTs must be CC0/owned; the app ships no packs.
- Fast ops need small models; quality needs the strong one: keep both and route by lane.
- Browser preview can drift from the final render if it diverges from the renderer: use the same page and the same `seek`, and diff one frame per scene in tests.
- Claims stay honest: speed and quality numbers only from our own benchmark.
