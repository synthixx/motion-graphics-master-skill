# Creator raw → motion edit (mode of motion-graphics-master)

Use when the input is **raw talking-head footage** (phone clip, interview, podcast cut, client upload) and the output
is a creator-style edited Reel/Short, optionally shown as a **Before/After** showcase (raw small, edited big) for an
editing service. Everything below was measured from 7 successful before/after reels (1 fps sheets, 10 fps motion
strips, scene-cut detection, loudness and onset analysis); numbers are medians, not guesses.

**A new edit starts with `python S/film/start.py next <film>`** (the clip lies in the film's folder; cards in `steps.md`): brief, story, shots, stills and film each get their yes there. This page is the toolbox
for steps 4 to 7: how to cut, caption, zoom, mix and check. Leave `out/still_*.jpg`, `out/draft.mp4` and `out/film.mp4` in the film's folder, whichever tool made them. Below, `plan.md` is the page of a classic
project; on the road its lines go into `spec.md`. A clip in which nobody speaks (music, a place, a product) needs no transcript: skip steps 2 and 4 and cut on what happens in the picture.

`S` = this skill's folder (`motion-graphics-master`). One project folder per video; the Reel and its before/after
showcase are two compositions in the SAME Remotion project on the same `edit/` cut list.

## Default: keep the raw continuous, edit ON it (user correction, 2026-12-08)
A showcase / creator edit of a clip that is already a good take is **not trimmed**: the speaker plays continuously
(same `trimBefore` in both cards, lips in sync) and the edit is everything on top: zoom in/out on emphasis
(`speaker-punch`), captions INSIDE the video frame (`caption-in-frame`, never a headline band above the cards),
cutaways with the speaker as a thumbnail (`speaker-pip`), chips/rings/phones as motion graphics, SFX, music bed.
Run steps 2–4 (paper edit, silence and retake cuts) only when the raw really has retakes, false starts or long
dead air, or the user asks for a cut-down. Choose one continuous 12–40 s stretch with a clear start and end instead.
Proven recipe: pick ONE reference reel, measure it (`ref_study.py` + full frames), and rebuild its layout, beat
timing and motion on the raw (see `style-profile.md` → "Learn by recreating"); a mismatch list is the fastest teacher.

## The editor's order (cut-down mode: retakes / dead air / user asked for a shorter edit)
| # | Step | Do | Gate |
|---|---|---|---|
| 1 | **Watch the raw first** | 1 frame / 10 s contact sheet (`ffmpeg -vf "fps=1/10,scale=240:-1,tile=8x5"`) + listen to the transcript. Note: framing, light, slates, where the good answers are. | you can say what the clip is about and where the best 15–40 s are |
| 2 | **Paper edit** | `uv run --with faster-whisper --with numpy python S/scripts/raw_review.py raw.mp4 -o review --lang en` → read `review/review.md`. It groups **retakes** (same opening words), keeps the most complete take, drops false starts and fillers, cuts every pause > 0.35 s by ear (RMS, not Whisper times) and trims dangling "so/and". | every KEEP/DROP in review.md agrees with your ear; fix `cuts.txt` by hand where not |
| 3 | **Select** | Keep ONE story of 12–40 s: hook line first (strongest claim/question), then 2–4 supporting lines, then the CTA line. `cuts.txt` order IS the edit order: move the line to the top to open with it; delete lines to drop them. Long raw (minutes): pick the best answer first, then keep only its lines. | each line has one job |
| 4 | **Cut list** | `python S/scripts/cut_list.py review/raw_words.json review/cuts.txt -o edit --fix '{"jhon":"John"}'` → `edit/words.json` (edit time, one line per cut) + `edit/cuts.json` | speech ≥ 3.0 words/s, pauses ≤ 5 % |
| 5 | **Media** | video: `ffmpeg -i raw -an -vf "fps=30,scale=W:H" -c:v libx264 -crf 18 -g 15` (autorotate, CFR, dense keyframes for seeking). 16:9 source into 9:16: crop on the face (`crop=ih*9/16:ih:x_face:0`) or keep 16:9 cards stacked (raw below, edit above). Voice: `highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=7` | plays in Studio, no clicks at cuts (kit fades 2 f) |
| 6 | **Edit plan** | per line, pick ONE treatment from the table below (vary; nothing 3× in a row); mark the punch word of every line | plan written in plan.md |
| 7 | **Build** | `new_project.py <dir> --words edit/words.json --audio ...`; copy `assets/kit/before-after.tsx`; Film.tsx = layout + `CutVideo` + `CutAudio` + treatments | `npx tsc --noEmit` |
| 8 | **Sound** | music bed + SFX per the numbers below | levels in range |
| 9 | **QA + critic + Studio** | master loop step 8–9; critic gets STUDY numbers + this file | checklist below |
| 10 | **Delivery** | the user renders the MP4 from Studio (or explicitly asks you to render); for a client: 9:16 H.264, −14 LUFS, no burned-in watermark unless they asked | user has the file |

## Measured style numbers (what makes it look "edited")
| Thing | Number |
|---|---|
| Length | 15–49 s, median ≈ 33 s |
| Speech after the edit | 3.1–4.1 words/s; pauses only 1–5 % of runtime (silence is cut, not kept) |
| Visual change | a cut, cutaway or punch every **1.3–3.4 s** (median ≈ 2 s); transitions are 3-frame blur/flash, not wipes |
| Captions | **two-tier**: small thin setup line (≈ 26–34 px at 1080 w) + **big punch line 2–3× larger** directly under it, centred at 55–75 % of the edited frame's height |
| Punch font | condensed display (Bebas Neue / Anton class) OR editorial serif italic (Instrument Serif class) OR heavy sans; ONE accent colour per video with a soft same-colour glow |
| Caption motion | each word pops in within **1–2 frames** when spoken (scale 1.25→1), the punch line **builds word by word** ("HELP → HELP YOU → HELP YOU FIX IT"), the block **cuts out hard** at the line end. No slow fades, no grey "not yet spoken" words |
| Punch-in | sentence start and emphasis word: zoom +0.15…0.3 in 4–6 f, then a slow push; flash punch (zoom + motion blur + white flash, 6 f) on the biggest beat |
| Cutaways | 1–3 s, on concrete nouns (a number, a product, a place, a problem): paper/3D object, phone UI, chips list, map; speaker dimmed/blurred behind or hidden |
| Graphics behind the speaker | big word or logo grows from *behind* the subject (needs a cut-out; skip if no segmentation) |
| Focus device | corner brackets drawing in around the face in 5 f on a "you"/"I'm here" beat |
| Grade | edited: contrast 1.1, saturation 1.15, light vignette; raw stays untouched |
| Loudness | master **−14 LUFS** (all 7 references); voice dominant; music bed 8–12 dB under speech; SFX on visual changes, ≈ 0.4–0.8 transients/s |

## Treatment menu for one line (pick by what the line says)
| Line says… | Treatment |
|---|---|
| a claim / hook | punch word huge in display font, flash punch on it |
| a number / time / money | counter or calendar/paper card, speaker split aside |
| a name / role | name card (bar + name + role + logo), on empty background area, never on the face |
| a list ("A, B and C") | chips appearing one per spoken word |
| a process / tool | node flow or phone/UI mock as a cutaway (generic, no fake brand UI) |
| emotion / "you" | focus brackets + punch-in on the face |
| the CTA | button/keyword animation + the fixed CTA block pulses once |

## Before/After showcase layout (9:16, `assets/kit/before-after.tsx`)
- Raw card ≈ 33 % width left (x 52, y ≈ 600, 360×640), edited card ≈ 58 % right (x 400, y ≈ 330, 628×1116), overlap ≤ 30 px.
- Pills above each card: raw = small, grey/neutral; edited = bigger, accent fill, pulsing dot. Put the proof in the pills
  (e.g. "RAW · 38 s" / "EDITED · 14 s", or "$10 edit" / "$150 edit").
- `SourceTimecode` under the raw card jumps at every cut (the viewer sees what was removed).
- Both cards play the SAME cut list (lips in sync); only the edited audio is heard.
- Optional one-line hook above (y ≈ 150–230) and a 2-line CTA below the cards (small setup + big keyword), inside
  y ≤ 1620 (Instagram's bottom UI covers the rest) and x ≤ 960 for text.
- Outro (2–3 s): raw length struck through → edited length counting down.

## Raw footage: legal sources only
Own clips or a client's clip (with their OK) first. Public domain: NASA raw interview "Soundbites"/"Interviews"
(`https://images-api.nasa.gov/search?q=interview&media_type=video`; add "Footage: NASA (public domain). Not
affiliated with or endorsed by NASA."). Pexels/Pixabay talking heads only if the speech is real. Never re-use other
creators' reels, podcasts, TV or celebrity interviews, even as "raw".

## QA (in addition to the master checklist)
- [ ] no false start, filler or pause > 0.35 s survives (listen to every cut point once in Studio)
- [ ] a visual change at least every 3.5 s; no treatment 3× in a row
- [ ] captions: every word appears on its spoken frame, punch word in the display font, no text on the face
- [ ] no graphic covers eyes/mouth; name cards and buttons sit on background areas
- [ ] master ≈ −14 LUFS, music under the voice, SFX on visual events only
