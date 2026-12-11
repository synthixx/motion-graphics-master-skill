---
name: storymotion
description: Use when the owner types /storymotion, or gives a script and wants it as a "motion graphic voice reel" in the Alight-Motion / After-Effects editor style - one card per phrase, small setup words typing in on the voice + one huge key word, a cut-out hero object (statue, compass, brain, money, clock) on a disc or ring, lit paper / gobo grounds, calm soft dissolves between cards, owner handle on every card. Also when the owner wants a reel on a topic with NO script (it writes topic + script itself) - and for every film it writes one AI asset-sheet image prompt (all heroes/characters on one sheet) and cuts the returned sheet into cut-outs. Builds a 9:16 Remotion project and opens Studio; never renders the final.
---

# storymotion

Turns a script into a 9:16 reel in exactly the style of the 9 reference reels studied on 2026-12-11
(`D:\VideoArchive\refs\storymotion\STUDY.md`). Built on motion-graphics-master (its scaffold, eases, `bar_check.py`,
`smooth_check.py`, `ref_study.py`); this skill adds the kit `assets/kit/sm.tsx`, the fonts and the card grammar.
Load `ponytail` + `karpathy-guidelines` too. Owner speaks Roman Urdu; owner renders himself (never deliver a final render).

## The grammar (non-negotiable; numbers in references/style.md)
1. **One spoken phrase = one card.** Each card has a small **setup line** (typed word by word on the voice), ONE huge
   **KEY word** (2-2.5x the setup size, accent colour, blur-in), and ≤ 1 **cut-out hero** (never a full-frame photo).
2. **Cards dissolve calmly (owner 2026-12-11: "the leaving scene should barely be felt").** The outgoing card only
   drifts ~6 % in its exit direction (16 f) while it fades under the next card (last 12 f). The next card drifts in
   8 % from the opposite side with fade + soft blur and a long 36 f tail. Cards overlap 14 f (`<Shot from={C[i] - 14}>`);
   the picture leads the voice by ~8 f. Never a fast whip, never a hard cut, even into dark cards. This is the kit's
   `Shot` default: do not pass bigger `dist` or shorter `inF`.
   **Sound:** one quiet air sweep (sk-airy-sweep / sk-breath-whoosh, volume 0.12) 14 f before each card change, soft
   pops 0.14 on chips; voice loudnorm so the mix reads -14 to -16 LUFS (`mix_check.py`). No loud whooshes.
3. **Nothing is ever still.** Shot push +8 %, floating heroes, spinning gobos / stars / dashed rings, drifting window light,
   sliding bricks. Reference median frame change = 5 (DdJi).
4. **Lit grounds.** Paper with a radial light, blurred window panes, faint plant shadow, or black flower gobo shadows,
   grid paper, barcode, crop marks. Dark cards: black + red bloom or a spotlight cone, neon glow keys.
5. **One look per film** (`LOOKS` in sm.tsx: peach, navy, cream, mono, mint, noir, yellow; tweak the accent per story).
   ≤ 2 faces per card: setup face + key face, plus at most one script/blackletter word per film.
6. **Owner handle on every card:** `tag(y)` in the template (e.g. `@jawadzaheer` for the Jawad Zaheer channel; the account's
   handle from its STRATEGY.md otherwise). Poppins 500, 34 px, ~30 % opacity, bottom centre (y 1660) by default; move it
   to the top (y 180) on cards whose hero fills the bottom; light version on dark cards. Never over a hero, key or chip.
7. **Ending:** a punch card (crowd, spotlight, walking figure) then the CTA / comment keyword the account uses.

## Loop: script → plan → asset sheet → build → check (each step has a gate)
0. **Topic + script, only if the owner gave none** (references/script.md): pick the account, a topic not in its video
   log, and write a 12-60 s picture-first script (12-25 s for one idea) (hook → turn → proof → lesson → comment-keyword CTA), every phrase
   with one drawable KEY. Gate: the self-check in script.md. Save `projects/<slug>/script.txt`.
1. **Plan** `plan.md` in the project (format: references/plan.md): one row per phrase with setup / KEY / hero +
   treatment / device / enter → exit, plus Look, faces, assets with licences. Read only the account's STRATEGY.md.
   Think like the editor: each hero is a symbol of the KEY (seconds → clock), never a literal stock scene.
2. **Asset-sheet prompt** (references/asset-sheet.md), for the owner's script too: turn the plan's hero column into
   ONE image prompt (≤ 9 items + 1-2 spares, same character described once, flat background, no text), save it as
   `projects/<slug>/sheet/prompt.md` and give it to the owner in a code block (with the script, if you wrote it).
   **This is the one pause.** Start the voice in the background meanwhile:
   `uv run engine/tts.py --file <script.txt> -o projects/<slug>/audio/vo.wav --voice <v> --max-pause 0.35`
   (Jawad Zaheer channel: his cloned voice per `Jawad Zaheer/MASTER_WORKFLOW.md`). Gate: words.json has every word.
3. **Assets.** The owner's sheet → `python scripts/split_sheet.py <sheet> rm/<slug>/public/img --names <plan order>`
   → look at index.jpg (whole items, no halo, right names). Anything missing, or the owner says "skip": the owner's
   pack `D:\jawad zaheer\video assets` (vibe-cutter cut-outs), then `engine/asset_hunter.py search|icon|icon3d`
   (references/assets.md), every image through `scripts/prep_cut.py` (`--hard` for sticker/halftone heroes).
   Log credits.json (AI sheet items: `"source": "AI asset sheet (<generator>)"`; realistic people → AI disclosure).
4. **Scaffold:** `python scripts/new_story.py rm/<yyyy-mm-slug> --words .../words.json --audio .../vo.wav --music <bed.mp3>
   --node-modules D:/Desktop/videostudio/rm/2026-12-twitter-odeo/node_modules` (shares node_modules by junction).
5. **Build** `src/Film.tsx` from `assets/template/Film.example.tsx`: copy its pattern card by card. Key everything with
   `say('phrase')` / `at('word')` (punctuation-proof), never hand frame numbers for type.
6. **Check** (all must pass before Studio):
   - `node qa-stills.mjs <mid-frame of each card>` → look at every still: key readable, hero ≥ 55 % width, nothing
     clipped by the 9:16 safe area (top 230 px / bottom 380 px hold no key text), no two cards alike, handle clear of every object.
   - `npx remotion render src/index.ts Main out/qa.mp4 --scale 0.5` (QA only) →
     `python <mgm>/scripts/smooth_check.py out/qa.mp4` must **PASS**.
   - `uv run --with numpy --with pillow python <mgm>/scripts/bar_check.py <a reference reel> out/qa.mp4` → cuts/10s,
     motion, fill, colourful all `ok` (references/style.md lists which reference per look).
7. **Studio:** add a `.claude/launch.json` entry on a free port (`npx remotion studio src/index.ts --port <p> --no-open`),
   `preview_start`, give the owner the link. Update the account's video log. No final render.

## Files
- `assets/kit/sm.tsx`: LOOKS, say/at/end, Ground, Flower, Grid, Barcode, Shot, Line, Key, Cut, Disc, Tracks, Arc,
  Ring, Glow, Tape, Spot.
- `assets/template/Film.example.tsx`: "Clients buy attention" (11 cards, peach look, calm dissolves, handle tag,
  quiet SFX); the owner approved it 2026-12-11. `plan.example.md` is its plan. `Film.quiet.example.tsx` is the older
  mono sample (more devices: Flower, Grid, Barcode, Tape, Spot); copy devices from it but keep the new Shot timing.
- `assets/fonts/`: Marcellus, Poppins 500/700/800, Bodoni Moda italic, Pinyon Script, Oswald, Playfair italic,
  UnifrakturMaguntia, Instrument Serif italic (all SIL OFL).
- `scripts/new_story.py` (scaffold), `scripts/prep_cut.py` (one cut-out), `scripts/split_sheet.py` (asset sheet →
  many cut-outs + index.jpg). All have `--selfcheck`.
- `references/script.md` (topic + script formula), `references/asset-sheet.md` (image prompt template + split),
- `references/style.md` (exact numbers + proof), `references/plan.md` (plan format + card recipes),
  `references/assets.md` (sources, licences, treatments), `references/niche.md` (what this style fits).

## Legal
Never reuse the reference reels' footage, music, logos or AI images. Owner pack images are the owner's (he supplied
them); stock from Pixabay / Pexels / Wikimedia / Openverse with credits; logos only to identify. Never print `.env`.
