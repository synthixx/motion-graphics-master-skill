# Three measured looks (2026-12-12)

Built from the v2 reference measurements (rules in `references/inventions-story.md` → "Measured style rules v2").
Copied from the test project `rm/2026-12-synthixx-style-test` (same 9 s line in every look; Studio port 3040).

- `common.tsx` — shared kit: `timing(voice)` (word → frame), `life` (soft 22 f entry → endless drift → silent 12 f exit),
  `Obj` (cut-out + contact shadow, grid or blur reveal), `Typed` (letters with blur tail), `Spoken` (words light up on
  the voice), `Sfx`, `Sound` (voice first, then the music bed), `ease` (entries) and `glide` (camera/page moves).
- `A.tsx` Ink One-Take: one world, duotone cut-outs on a lit vignette, condensed key typed by letter, satellites,
  one object persists across beats.
- `B.tsx` Paper Line: cream paper, camera glides down a timeline with motion blur, number count, pills, highlighter, bars.
- `C.tsx` Studio Card: white studio, one floating card that never leaves, pages scroll inside it, sans + italic accent, depth chips.

Copy the four files into a new project's `src/`, replace `puck.json` / `fenrir.json` imports with your words files, swap
PNGs and words. Measure the QA render with `scripts/deep.py` and compare with the reference median (settle 8-10 f,
zoom ≥ 2 %/s or camera travel, ≥ 4 events / 10 s, picture 1-3 f before the word).
