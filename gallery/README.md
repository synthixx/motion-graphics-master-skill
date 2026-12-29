# Move gallery

- `index.html` + `moves.json`: a static page listing every move (search, family filter, 9:16 / 16:9, copy id).
  `moves.json` is generated: `python scripts/moves_catalog.py` (also writes `legacy/guides/moves.md`).
- `lab/`: a Remotion project with every move as `<id>-v` (1080×1920) and `<id>-h` (1920×1080), using its demo props.
  - QA sheets: `node gallery/lab/stills.mjs card-deal,stat-punch auto:4` → `out/lab/<comp>/sheet.jpg`
  - Studio: `npx remotion studio gallery/lab/index.ts --public-dir assets`
  - Previews: `node gallery/lab/previews.mjs all 0.4` → `gallery/previews/<comp>.mp4|.jpg` (≈ 25 min for all on a GTX 970)

Previews are not committed (they would bloat every clone). They are published as assets of the
[v3.0.0 release](https://github.com/synthixx/motion-graphics-master-skill/releases/tag/v3.0.0) (120 files: an mp4 + a
jpg poster per move and aspect). To see the gallery with them: run `python -m http.server 8000` in `gallery/` and open
`http://localhost:8000/?media=https://github.com/synthixx/motion-graphics-master-skill/releases/download/v3.0.0/`
(or render them locally with `previews.mjs` and open `http://localhost:8000` without `?media`).
New release: `gh release upload <tag> gallery/previews/*`.
