# Synthixx Live Editor — status + 10x plan (v3.7)

## Kya ban chuka hai (tested)
- `/editor` : monitor (live page seek, no render), 8 tracks, agent-coloured clips + cursors, edit log, inspector, library panel (drag-drop, audition), macros (Auto SFX / Music / Grade), undo, export, "Ask AI" bar.
- Ek shared timeline + append-only op log: human aur agents same validated ops use karte hain, sab undoable. SSE se UI update: 6 parallel agent ops → UI 91-117 ms.
- Library: `node cinema/library.mjs setup` (≈15 s): 54 SFX, 6 music beds, 11 LUT, fonts — generated locally, licence issue zero. setup.sh me auto. Optional: Freesound CC0 (FREESOUND_API_KEY), Pexels (PEXELS_API_KEY), zip packs.
- Export: ffmpeg compose (b-roll overlay, LUT, ducked music, loudnorm -16).
- Agent tools: library_search, timeline_get, timeline_ops, auto_sfx/music/grade.

## Abhi untested / honest gaps
Real provider keys, Freesound/Pexels/pack fetchers, Windows/Electron, real GPU, grade preview sirf approximation, footage captions ko cover karta hai.

## 10x roadmap
1. **Speed (P1)**: scene-level parallel render workers (CPU cores), chunk cache already hai → draft 5-8x. Metric: 60 s video draft < 60 s.
2. **Swarm (P2)**: lanes = sfx / music / grade / b-roll / captions-QA agents, har ek apni track + cursor; planner → parallel → reviewer. Metric: full sound-design pass < 90 s.
3. **Vision QA loop (P3)**: har edit ke baad frame snapshots + audio meters model ko; auto-fix (overlap, clipping, loudness, text overflow). Metric: 0 manual fixes on 10 golden videos.
4. **B-roll intelligence (P4)**: Pexels/own footage tagging (CLIP-style local embeddings), script sentence → best clip, trim to beat.
5. **Beat/cut engine (P5)**: music beat grid, cuts snap to beats, speed ramps, J/L cuts.
6. **Scopes + colour (P6)**: waveform/vectorscope panel, real LUT preview via WebGL.
7. **Desktop pack (P7)**: Electron, one-click installer, library + models first-run wizard, auto-update.
8. **Styles & memory (P8)**: brand kits, "edit like this video" reference analysis, per-user taste memory.
9. **SaaS (later)**: accounts, cloud render queue, shared projects.

Order: P1 → P3 → P2 → P4 → P5 → P7. Har phase ka benchmark `agent/bench.mjs` me golden set pe.
