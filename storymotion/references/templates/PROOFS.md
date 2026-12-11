# Proof recreations (2026-12-11): first 3 cards of each reference, substitute hero art, honest numbers
Compared with `bar_check.py` (reference first), `smooth_check.py`, `mix_check.py` and a frame board (`D:\VideoArchive\refs\storymotion\_scripts\board.py`).
Projects: `rm/2026-12-storymotion-t3-proof`, `-t2-proof`, `-t4-proof` (boards in their `out/board_*.jpg`).

| template | clip | smooth | mix | cuts/10 s | motion | fill | colourful |
|---|---|---|---|---|---|---|---|
| T3 vs DXtv | 8.7 s | PASS (2 planned hard cuts) | -15.4 LUFS PASS | 3.43 (1.29x) ok | 0.29x LOW | 0.98x ok | 1.42x |
| T2 vs DRhM | 7.1 s | PASS | -15.0 PASS | 4.29 (1.80x, short clip with 2 cuts) | 0.16x LOW | 0.93x ok | 0.19x LOW (only 3 grey cards; the ref's later cards are coloured photos) |
| T4 vs DWbR | 6.7 s | PASS | -15.1 PASS | 0.35x (ref counts its white dips as cuts) | 0.54x LOW | 0.58x LOW | 1.11x ok |

## What matches (frame boards)
Layout, type hierarchy, palette, hard-cut rhythm, typed key with cursor, notification stack, highlight bar, ribbon, dotted ring, flower gobo, window light, micro labels.
## What does not (do not claim otherwise)
- Hero art: references use AI-made characters / real product photos; proofs use substitutes (statue head, 3D TV, Thinker, silhouette, CSS globe, rocket, briefcase).
- Motion is 0.16-0.54x of the references: they are low-res compressed clips (360-540 px) whose noise and fast typing/hero zooms raise the metric; in our own T1 proof it was 0.7-1.15x.
  If a film must feel busier, raise `Cut idle` to 1.5-2 and add a second moving device per card.
- Fonts are visual candidates (Poppins ExtraBold for Montserrat, Oswald/Playfair for the condensed / italic faces); a render-and-diff font match is still to do.
- T5-T9 (Da6i, DbYV, DaFp, DXpQ, DcVR) are not studied yet.

## Full-film test: Synthixx "Your website looks fine to you" (2026-12-11, 23 s, 8 cards, AI sheet heroes)
- Built from T3 look with calm dissolves + static text (`push={0}`) after the owner saw text wobble in the hard-cut version.
- `smooth_check` PASS (0 spikes, 0 freezes; the CTA card needed spinning gobos); `mix_check` PASS -14.6 LUFS.
- `bar_check` vs DXtv: cuts/10s ok, fill ok, colourful ok, **motion LOW 0.41x** (static text is deliberate; references are compressed clips, see above).
- Found + fixed: `split_sheet.py --key` removed white faces/screens inside items; now only edge-connected background is keyed.
