# Synthixx Engine 3.3 — what exists per phase, how to run it, what is still untested on real hardware

| Phase | Where | Run | Status |
|---|---|---|---|
| A core | `cinema/make.mjs`, `lib/align.py`, `doctor.mjs`, `golden.mjs` | `node cinema/make.mjs <dir> --dry/--draft` | tested |
| B motion | `lib/motion2.js` (captions, camera push/punch, morph, recipes: title list timeline quote cta logos), `analyze.mjs`, `assets_prep.mjs`, music bed (`"music":"synth:bright|calm|tense"` or file) | see SKILL.md §Engine 3.3 | tested |
| C desktop | `desktop/` Studio UI (see below) + Electron shell | `node desktop/local.mjs` (browser) or `cd desktop && npm i && npm start` | studio server tested here; Electron window + Windows installer (`npm run dist`) need a real PC |
| D render farm | `farm/worker.mjs`, `farm/farm.mjs` | worker: `node farm/worker.mjs --port 7070 --token T` on each GPU/CPU box; head: `node farm/farm.mjs <dir> --workers http://h1:7070,http://h2:7070 --token T` | tested with 2 local workers; real speedup + worker-kill resume need real machines |
| E SaaS/API | `saas/server.mjs`, `saas/admin.mjs` | `node saas/admin.mjs create-key me 100; node saas/server.mjs` -> web editor at `/`, REST `/v1/render` | tested end to end (credits, queue, refund on failure). Missing for production: HTTPS reverse proxy, real billing provider wiring, object storage, per-user Linux sandboxing |
| F multi-master + languages | `cinema/master.mjs`, `"ttsLang"`, `"voiceFile"`, `"rtl"` | `node cinema/master.mjs <dir> --formats 9:16,16:9` | master/anchor unicode implemented; Hindi/Urdu quality needs checking on a PC with fonts |
| G marketplace + MCP | `cinema/recipe.mjs`, `mcp/server.mjs` | `node cinema/recipe.mjs validate|pack|install`; MCP config in file header | tested |
| H frontier | `docs/FRONTIER.md` | — | design only |


## Studio (desktop/) - how to use
`node desktop/local.mjs` then open http://localhost:5050 (or `cd desktop && npm i && npm start` for the app window). Projects live in `~/SynthixxProjects` (override `SYNTHIXX_PROJECTS`).
1. New project: name, format, brand, paste script -> scenes are drafted automatically.
2. Analyse timing: voice + exact word times appear on the timeline. Select a scene, use "Pick word" and click a word to anchor it.
3. Draft preview (fast) -> edit -> Render final / Both formats.
4. Brand tab: save colours, font, logo, voice, music once; "Apply to this project" writes them into video.json.
5. Skills tab: add recipes, save your own scene presets, copy an AI brief for Claude/Antigravity.
UI smoke test: `node desktop/test/ui_smoke.cjs` (needs the server running).
