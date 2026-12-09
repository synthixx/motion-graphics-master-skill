# Move gallery

- `index.html` + `moves.json`: a static page listing every move (search, family filter, 9:16 / 16:9, copy id).
  `moves.json` is generated: `python scripts/moves_catalog.py` (also writes `references/moves.md`).
- `lab/`: a Remotion project with every move as `<id>-v` (1080×1920) and `<id>-h` (1920×1080), using its demo props.
  - QA sheets: `node gallery/lab/stills.mjs card-deal,stat-punch auto:4` → `out/lab/<comp>/sheet.jpg`
  - Studio: `npx remotion studio gallery/lab/index.ts --public-dir assets`
  - Previews: `node gallery/lab/previews.mjs all 0.4` → `gallery/previews/<comp>.mp4|.jpg` (≈ 25 min for all on a GTX 970)

Previews are not committed (they would bloat every clone). To publish: upload `gallery/previews/*` as assets of a
GitHub release (`gh release upload v3.0.0 gallery/previews/*`) and serve the page from GitHub Pages; open it with
`index.html?media=https://github.com/<owner>/<repo>/releases/download/v3.0.0/`. Locally: `python -m http.server`
in `gallery/` and open `http://localhost:8000`.
