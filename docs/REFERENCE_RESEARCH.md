# Reference research register (V2)

What V1 and V2 were learned from. Reference media is studied privately and is **not** in this repo (other creators'
work). Re-measured 2026-12-09 with `scripts/ref_study.py`; the qualitative notes come from looking at 1 fps sheets,
10 fps motion strips and full-resolution frames.

## A. Motion-graphics reels (V1 source, studied 2026-12-06, re-measured 2026-12-09)
| Reel (Instagram id) | Inspected | What makes it work | Generalised into | Don't copy |
|---|---|---|---|---|
| DdhRC8bsfM8 (9:16, 13 s, story) | sheet, strip, numbers | 0 hard cuts; one scene per idea; words appear on the voice, one keyword restyled; cut-out photos on a page | `BlurWords`, word rules, "chained" test | their photos, layout, CTA wording |
| Dbc1KrKh2wV (9:16, 25 s, agency ad) | sheet, numbers | light ↔ dark background flips on each beat; inline icon inside a sentence; real screenshots as proof | `bg-flip`, `word-slot`, `InlineSlot` | colours, brand |
| DTkR1ctDYYb (16:9, 40 s, SaaS) | sheet, numbers | 17 short cuts; 2–4 words + ONE icon per line; one accent colour | one-accent rule | product UI |
| DWeq9OwE3MM (16:9, 16 s, UI story) | sheet, strip, numbers | one morph chain, never a cut: button → menu → card → progress → ✓ | `morph-chain`, `morphBox` | Google Drive UI |
| DcwC2_BMcNV (1:1, 13 s, widgets) | sheet, numbers | camera locks on one widget at a time; ring fill easing "sells it" | `Ring`, one-focal rule | Apple widgets |
| DeZCLJBBrmn (9:16, 12 s, easing cheat-sheet) | sheet, numbers | easing by purpose (in/out/in-out/overshoot/linear only for mechanical) | `EASE` | — |

## B. Before/after editing-service reels (creator raw → motion edit, studied 2026-12-08)
| Reel | s | Hard cuts | Visual changes /10 s | Holds | LUFS | Hits/s |
|---|---|---|---|---|---|---|
| DebqimDM7Dt (recreated 1:1 on NASA footage as a study) | 15.2 | 0 | 4.6 | 25 % | −14.2 | 2.8 |
| DbI1k41zD7J | 35.7 | 9 | — | 38 % | −14.1 | 2.9 |
| Dc8gwHuMHG4 | 49.1 | 6 | — | 58 % | −14.0 | 1.5 |
| DdM89KRMPBJ | 23.8 | 0 | — | 32 % | −14.4 | 2.3 |
| DetUdfLCZdC | 45.5 | 0 | — | 71 % | −14.1 | 1.5 |
| DgS33TgBARm | 32.7 | 1 | — | 48 % | −14.1 | 1.1 |
| DghsG8Th6Bo | 26.2 | 0 | — | 75 % | −14.0 | 2.4 |
What they share (became `creator-raw-motion-edit.md`, `before-after.tsx`, the footage devices):
raw card small left, edited card big right, pills on the card edges, two-line CTA under the cards; the speaker
plays **continuously**; the edit is zoom in/out on emphasis, captions **inside** the edited frame (small setup +
big punch word), cutaways where the speaker becomes a thumbnail, chips/rings/phones as graphics, one flash punch.
Don't copy: their footage, music, logos, exact CTA lines, watermarks.

## C. Measured facts that changed V2 decisions
- **Loudness**: 12 of 13 references sit at −14 ± 0.4 LUFS (one at −17.5). → `mix_check.py` target −14 ± 2.
  Their true peaks are often above −1 dBTP after Instagram's AAC encode; we keep −1 dBTP as the safe master ceiling.
- **Cut detection lies for layout reels**: before/after reels report 0 hard cuts because the cards stay; changes
  happen inside a card. → `ref_study.py` also counts partial-frame changes (threshold 0.08): 3.8–4.6 per 10 s
  (≈ one every 2.2–2.6 s), matching the hand-measured ~2 s rhythm.
- **Holds are normal**: 18–75 % of 0.1 s steps have almost no pixel change. Premium ≠ constant motion. → `hold`
  device, "stillness is a choice" in `modes.md`, critic flags "nothing ever holds still".
- **Hits/s 0.2–2.9** (median 1.6): including word pops and music transients, so the SFX ceiling of 4–10 per Short
  (V1) stays; `transients_per_s` from a user's own references now sets their profile's ceiling.
- **User correction (2026-12-08)**: trimming a good take into a jump-cut edit was rejected ("bhot zyada part cut
  kye"); continuous raw + motion graphics + in-frame captions + zoom was accepted after a 1:1 recreation. → V2
  makes continuous the default and the "learn by recreating" loop part of `style-profile.md`.

## D. External sources checked (2026-12-09)
| Topic | Source | Used for |
|---|---|---|
| Skill format | https://agentskills.io/specification | frontmatter limits, `license`/`compatibility`, < 500-line SKILL.md |
| Cross-agent paths | Codex, Gemini CLI, Cursor skill docs as summarised by several 2026 write-ups (see COMPATIBILITY in README) | install paths `.agents/skills`, `.claude/skills`, `.gemini/skills`, `.cursor/skills` |
| Pexels licence | https://www.pexels.com/license/ | free, no credit needed; no bad-light/endorsement use; no redistribution as stock |
| Openverse API | https://api.openverse.org/v1/ (anonymous calls tested) | image + audio search with `license_type=commercial,modification`, attribution strings |
| NASA media | https://images-api.nasa.gov (tested), NASA media usage guidelines | public domain footage; no endorsement, no logo use; third-party credits flagged |
| Freesound | API needs a token (tested: 401 anonymous) | reached through Openverse audio instead (CC0/BY previews) |
| Loudness | ffmpeg `ebur128` (EBU R128 / ITU-R BS.1770) | integrated LUFS, true peak, momentary curve |
