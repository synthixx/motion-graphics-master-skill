# Synthixx Cinema engine changelog

## 3.10 - Style Packs
- `styles/<id>/` packs: style.json (defaults merged under project video.json, pacing, grammar), STYLE_CARD.md, sample/, pieces/, assets/ (fonts), poster.jpg, preview.mp4. Loader `cinema/lib/styles.mjs`, CLI `cinema/styles.mjs` (list/show/card/validate/apply/clear). Set `"style":"<id>"` in video.json.
- 4 original packs: synthixx-core, synthixx-paperline, synthixx-volt, synthixx-clay (palettes inspired by general design conventions; no third-party template code copied).
- Captions accept color/bg/hi/shadow; storyboard apply no longer overrides a pack's defaults.
- Style Gallery `/styles` (desktop/style_routes.mjs), agent tools list_styles/style_card/apply_style, skill agent/skills/styles.md.

## 3.6 — Agent + Live Studio
- `agent/`: provider adapters (Anthropic, OpenAI-compatible), tools, loop (budgets, pause/resume/cancel, approvals, persistence, fallback, context budgeting), skills, mock/Demo model, benchmark, tests (`agent/test/adapters.mjs`).
- `desktop/live.html` Live Studio (`/live`), `/api/agent/*`, `/api/models`. `cli.mjs agent`.
- `cinema/lib/{history,checkrun}.mjs` shared.

## 3.5 — Intelligence layer
- `cinema/cli.mjs` (templates/new/catalog/check/render/inspect/history/dataset, JSON output), `AGENT_CARD.md`, `cinema/lib/inspect.mjs` (rendered-video QA), `cinema/lib/catalog.mjs` (shared), 7 templates + `@n` sentence anchors.
- Studio: template picker, project history snapshots + restore API.
- `list` recipe auto-fits long item text; landscape templates use mx 100.
- docs/INTELLIGENCE.md: audit vs Video Intelligence blueprint, gaps.

## 3.4 — Studio
- `desktop/`: full studio UI (blueprint design): preview player, timeline (scenes, exact words, waveform, captions, sfx, music), scene inspector with "pick word" anchoring, drag-reorder, undo/redo, autosave, assets manager (upload, logo finder, photo fetch, reference analysis), brand packs (colours, font, logo, voice, music; applied per project), skills (recipes catalog incl. project recipes, saved presets, AI brief), export (draft, final, both formats). Auto layout from script.
- Engine: `video.json` `font`/`fontFile`/`logo`; `build/scenes.json`; Windows python command (`SYNTHIXX_PYTHON`).

## 3.3 (Phases B-H)
- B: captions, 6 recipes, camera/morph helpers, music bed (synth/file), reference analyzer, assets prep, lint + schema validation.
- C: `desktop/` studio (local server + Electron shell). D: `farm/` distributed render. E: `saas/` API + web editor + credits. F: `master.mjs`, `ttsLang`, `voiceFile`, `rtl`, unicode anchors. G: `recipe.mjs` packs, `mcp/` server. H: design docs.

## 3.2 (Phase A)
- Render: chunked content-addressed cache + resume, dynamic worker queue, `--draft` (half-res, ~4x faster preview), adaptive motion blur, static-frame dedupe. Real speedup ~1.7x on the software rasteriser (cold 40 s video: ~6.5 min; draft ~90 s). GPU would be needed for more.
- Exact word timing: `lib/align.py` (sherpa-onnx ASR token timestamps, char-aligned to the script, snapped to audio onsets). Models in `cinema/models` (offline). Opt out with `"align": false` in video.json. Anchors `A('word')` now follow the real audio. Falls back to estimates if sherpa_onnx is missing.
- Frame 0 now renders correctly (seek offset 1e-4 s). Never put `contain:` on `#cam`/`.sc` (blanks the output).
- `--dry`: voice + anchors + bounds + duration/ETA without rendering. `doctor.mjs`: environment check. `golden.mjs [--draft]`: regression run over all examples.

## 3.7
- Live Editor (/editor): shared timeline + op log, humans and agents edit live, agent cursors, undo, WebAudio preview, export.
- Asset library auto-setup (cinema/library.mjs, setup.sh): sfx, music, LUTs, fonts; optional Freesound/Pexels/zip packs.
- Agent tools: library_search, timeline_get, timeline_ops, auto_sfx/music/grade.

## 3.8
- Voice Doctor (audio/voice_doctor.py): denoise, hum, repeat/false-start removal, gap normalisation, EQ/loudness, delivery report. Automatic for own recordings (voiceFile).
- Storyboard Director (cinema/lib/storyboard.mjs): plan + critic, CLI, agent tools storyboard_plan/storyboard_check, skill storyboard.
- stat piece: caption spacing; docs/VOICE_AND_STORYBOARD.md

## 3.9
- Voice Doctor: RNNoise neural denoiser, Otsu speech detection, sound-based repeat finder (no ASR needed), never cuts by script unless match >= 85%.
