# Phase H (frontier) — each item ships only behind a flag and only if it wins the golden/arena comparison

1. **GPU/native renderer** — the biggest speed lever (software raster ~0.14 s/shot here). Options in order: (a) Chromium with `--use-gl=egl`/ANGLE on a GPU box (zero code change; try first on the user's PC: run `node cinema/golden.mjs --draft` and compare timings), (b) WebCodecs/`HeadlessExperimental.beginFrame` capture to remove JPEG round-trips, (c) a Rust/Skia scene renderer for the Scene IR subset (recipes compiled to draw calls).
2. **Generative foundry** — an LLM writes new recipes (piece.js + recipe.json + example.json), `recipe.mjs validate` is the gate (static bans + render smoke test + lint), only passing recipes enter the user's library.
3. **3D / WebGPU layer** — three.js scene as a recipe (needs `vendor/three.min.js`; deterministic seek: drive camera/objects from timeline state only).
4. **Audience-twin advisory** — score drafts (hook strength in first 2 s, caption density, pacing from `analyze.mjs`) against references; advisory only.
5. **Render mesh** — farm workers behind a public queue with signed jobs; same protocol as `farm/`.
