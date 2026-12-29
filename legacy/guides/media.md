# Media: B-roll, photos, SFX, music, and the rights manifest

Every file in `public/` (except bundled fonts and `public/brand/`) needs an entry in `media.json`. `media.py` writes
it for you; `media.py check` must PASS before delivery; `media.py credits` gives the description's credit lines.

## B-roll director (per shot that needs real footage)
1. Read the shot's `Gets:` line. Write 2–3 **action** queries (what happens in frame, not the topic):
   "hand signs contract close-up", not "business deal".
2. `python <skill>/scripts/media.py search <provider> <kind> "<query>"`, then open the 3 best `page` links (or their
   preview frames) and judge: does it show THIS beat? orientation, ≥ 1080 px on the short side, ≥ shot length, no
   watermark, no visible brand you don't need, no recognisable people in a sensitive context.
3. `media.py get <n> --as <short-name>` → file + manifest entry. Trim with `trimBefore` in code, not a re-encode.
4. In the frame: B-roll is evidence, so frame it (card, phone, page) or grade it to the world; never 3 stock clips
   in a row. If nothing fits, build the picture in code (device catalog) instead of using a near-miss clip.

| Provider | Key | Good for | Licence in manifest |
|---|---|---|---|
| your own / client footage | none | the best option: authentic | `add … --license own|client` (keep their OK) |
| NASA (`nasa image|video`) | none | space, science, Earth, interviews | `pdm`: no endorsement, no NASA logo as decoration, read the description for third-party credit (flagged as `review`) |
| Openverse (`openverse image|audio`) | none | photos, illustrations, SFX (mostly Freesound) | cc0 / by / by-sa / pdm only (search filters commercial + modification) |
| Pexels (`pexels photo|video`) | free `PEXELS_API_KEY` | lifestyle / business B-roll | `pexels`: free, no credit needed; not of people in a bad light, no implied endorsement |
Unavailable provider or no network → say so, use local files (`add`) or build the shot in code. Never pretend a
search or download happened; never use a file whose licence you could not confirm (`check` fails `unknown`).

Never: Google Images, YouTube/TikTok/Instagram rips, TV, film, other creators' videos, celebrity footage, AI images
presented as documentary evidence (if you use generated art, label it as illustration).

## SFX
Local first: your own library (`add … --license own` or the licence it came with), then `media.py search openverse
audio "<physical event>"` (paper slide, card flip, cable click, low thump). Listen before placing: preview the mp3,
reject anything with music, voices, room noise or a long tail. Rules for WHEN to place sounds: `references/sound.md`.
AI-generated SFX (earshot etc.) are allowed, but check them the same way and record `--license own --source earshot`.
Paid libraries (Soundly, Artlist, Epidemic, Splice…): fine for the user's own videos under their subscription, never
committed to a public repo; record the licence name in the manifest.

## Music
Default ON for documentary, explainer, product, promo, talking-head; OFF (or very low) for tutorial, podcast, and
when the user's profile says so. Choose ONE track for the arc (tempo and mood of the whole video), instrumental,
with space for a voice. Sources: the user's licensed library first; else CC0 / CC BY tracks (Openverse audio,
`category=music`, check each page) recorded in media.json. A platform's in-app music licence does not cover a file
you render and upload elsewhere: note `platform-only` in `source` if that's the case.
In code: `<Audio src={staticFile('music/x.mp3')} volume={(f) => musicBed(f, words, FPS, TOTAL)} />` (kit): quiet
under speech, breathes up in pauses, fades in/out. A cut-led promo may sync cuts to the beat instead.

## Check the mix on the real render
Render a small preview (the user's OK is not needed for a QA preview; never deliver it as the final):
`npx remotion render src/index.ts Main out/preview.mp4 --scale 0.5 --crf 28` then
`python <skill>/scripts/mix_check.py out/preview.mp4 --words public/audio/words.json`
PASS = loudness −14 ± 2 LUFS, true peak ≤ −1 dBTP, voice ≥ 8 LU above the bed, no dead air > 1.5 s.
