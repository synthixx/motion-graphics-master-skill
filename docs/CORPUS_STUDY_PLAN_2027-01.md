# Corpus study + Plan B: remaining work (saved 2027-01-02)

Study folder (separate from this repo): `D:\Desktop\mgm-re-corpus`
Own files: `study.py`, `videos/`, `meta/`, `analysis/`, `sheets/`, `REPORT.md`.

## Done
- 111 films downloaded and indexed (`meta/index.json`):
  - 14 seed links from the brief
  - 67 YouTube finds (batch 1: 65 at 360p + 2 new at 1080p)
  - 30 Pinterest pins (EarnEdits boards + 1 My Media Clinic pin 972285007079943946)
- `study.py` commands: `search`, `batch2`, `download` (HQ <=1080p via `media_connect_frontend`), `pins` (Pinterest board 720p), `analyze`, `sheets`, `report`.
- User stopped downloading for now: work on the 111 already-downloaded films first.

## Paused / remaining downloads
1. YouTube batch 1: 68 of 135 picks were never downloaded (bot check before the HQ client fix).
2. Batch 2 search (32 approved keywords + 8 real-estate keywords) was started and then stopped; `selected_batch2.csv` was not finished.
3. Pinterest real-estate-style set: only 1 pin (972285007079943946) so far; target was 10+.
4. Old 360p study copies could be replaced with 1080p copies later.
5. Seed 11 (`https://pin.it/3VeTLGWJS`) metadata failed.

## Next steps (analysis of current 111)
1. Run `python study.py analyze` -> `corpus.csv`, `analysis/*.json`.
2. Run `python study.py sheets` -> contact sheets.
3. Run `python study.py report` -> `REPORT.md`.
4. Look at every contact sheet; add `[seen]` qualitative notes (grounds, type, UI cards, pacing, palettes, real-estate/marketing patterns) to `REPORT.md`.
5. Keep marks: `measured` / `seen` / `guess`; never describe unseen things.
6. Send short Roman-Urdu summary and wait for user's yes before any skill/repo change.

## Plan B rules (unchanged)
- Films-first rounds; blind choice by user; max 3 skill changes per round.
- Taste: light ground, real recorded sounds, slow real music; no docs/ledgers/tools unless a film needs them.
- Never push to `main`; `train/plan-b` branch only.
- Patch `~/Downloads/urdu-fix-train-round-1.patch` still missing; apply and run `pytest tests -q` when provided.
