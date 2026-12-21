---
name: synthixx-motion
description: DEFAULT way to make ANY motion-graphics / explainer / promo / short video for Synthixx (Jawad). Hand-directed cinematic videos, 60 fps, af_bella voice, smooth joined scenes, real assets, done with the cinema engine (node cinema/make.mjs). Use for every video request, whether or not the user says "synthixx motion".
---
# SYNTHIXX MOTION (the only video workflow; ignore anything older)
Owner: Jawad Zaheer Kayani (Synthixx, Pakistan). Talk to him in SHORT Roman Urdu, honest about gaps, no filler. He treats you as his personal AI. He loves the references `cinema/examples/synthixx_flow` (16:9) and `cinema/examples/synthixx_books` (9:16): EVERY video must reach that level of smoothness, polish and density, or better. Never fall back to older/simple styles. If you find old docs, old TS pipeline (`cli.ts`, `apps/`, `core/`), HyperFrames or "storyboard presets": do NOT use them.

## 0. First run on a new machine
`bash cinema/setup.sh` (installs Kokoro TTS, downloads the voice model from GitHub, self-tests `af_bella`, checks chromium+ffmpeg), then `export KOKORO_DIR=~/kokoro_models`. If the model cannot download, tell the user and ask him to allow github.com or attach `kokoro-v1.0.onnx` + `voices-v1.0.bin`. NEVER swap the voice (`af_bella`, speed ~1.02-1.04) or TTS silently.

## 1. Workflow (do this every time)
1. Topic: if the user gives none, YOU research a trending topic (web search) and pick one that needs NO real photos. Viral script: hook in the first sentence (visual hook in the first second), tight 30-60 s, one idea per sentence, curiosity gaps, ends with a CTA. Show him title + description only at the end.
2. Plan scenes (each scene = one sentence/idea, 9-14 scenes). Each scene must EXPLAIN something visually (UI mock, diagram, card stack, chart, flow), never only text on a blank page.
3. Assets: find logos yourself: `node cinema/assets_find.mjs <videoDir> openai nvidia ...` (2300 colour + 3400 mono vector logos). Reuse `assetlib/user/*`. Ask the user ONLY for photos of people, product shots, screenshots, and say exactly what (link/keyword). Upscale (4x) and background-remove low-res assets before use. Never invent fake photos/logos; generic graphics are labelled generic. If the user says "just make it", choose a topic needing no real assets.
4. Write `<dir>/script.txt`, `<dir>/video.json`, `<dir>/pieces/*.js` (copy the structure of synthixx_books). Use the KIT (section 4) instead of hand-rolling backgrounds/cards.
5. `node cinema/make.mjs <dir> --review` -> check `BOUNDS OK` and LOOK at `<dir>/review/contact_sheet.png` (and extra frames at hit points). Fix everything wrong. Repeat.
6. Final: `node cinema/make.mjs <dir> --motionblur 3` (3 sub-frames, filmic; ~13 min for 30 s of 9:16 on 2 CPUs: run detached `setsid nohup ... &`, poll with sleeps < 2 min). Verify: 60 fps, bt709, ~-16 LUFS, a few frames.
7. Deliver the mp4 (SendUserFile) + short honest note + title/description if asked. Save learnings to the project doc/memory.

## 2. Hard rules from the user (never break)
- Voice `af_bella`; silences are auto-trimmed (`trimvoice.py`); no other voice.
- NEVER show scene numbers/topic headers at the top of a scene.
- NO transition streak line, NO whoosh SFX at scene changes (defaults are off). Scenes are JOINED: whip/slide/fade overlaps, never hard cuts; the viewer should not feel the cut. Sounds only on visible actions (pop, tick, hit, soft).
- Cards/text small enough to carry MORE content per scene; scenes explain, density of small UI cards, depth blur, everything breathes (drift, tilt, parallax).
- Real assets only; first frame is never blank; end with a CTA/end card; complete mp4 delivered (not just a plan) unless he asks for plan first.
- Be honest: never claim a render is good if frames show problems. Report gaps.

## 3. Motion language (read MOTION_LANGUAGE.md and OPUS_DIGEST.md for detail)
- Easing: `soft` = cubic-bezier(.16,1,.3,1) for all entrances (default); `glide` for camera/whip/in-out; `flow` gentle in-out; `spring` / `springSoft` overshoot pops (counters, stamps, chips). Never linear except drifts.
- Entrance recipe: opacity 0 + y 40-60 + blur 12-14px -> clean, 0.5-0.9 s, `soft`; words staggered 0.12-0.16 s; keyword gets a highlight pill (scaleX from left) or colour change.
- Idle motion on EVERYTHING that stays on screen: slow drift tween (`ease:'none'`, whole scene length), tiny rotation, 3D tilt that settles (rotationX 15 -> 4), scale 1 -> 1.05, drifting gradient blobs.
- Hero element persists/morphs across beats (ring -> logo -> title; tile -> dashboard).
- Light <-> dark gradient scene swaps (white + lime blobs, deep green + glow blobs). Palette via `video.json "palette"` (K) so any brand works; default = Synthixx green + yellow carrier.
- Yellow carrier dash (`dashBar`) sweeps at some scene starts as the hand-off object.
- Depth: background cards blurred 3-8px + lower opacity; foreground sharp.
- Numbers count up (`countTo`), charts draw (stroke-dashoffset), stamps pop, toggles slide.
- Rhythm: accelerate with excitement, hold for the key reveal; one idea per scene.

## 4. KIT (in `cinema/lib/kit.js`, available in every piece; `K` palette)
`stage(c)` (call first), `BG(s,a,b,dark)` gradient bg with drifting blobs, `W1(tl,parent,text,t0,step,css,{gap})` -> `{row,ws}` blur-in words, `FT(tl,el,from,to,pos)` entrance fromTo that is hidden before start (USE instead of tl.fromTo for anything entering late), `fl(tl,el,t,{op,bl,dy,rz,life,ease,fy,s0,d})` floating-in + drift, `tilt(el,rx,ry,rz)`, `bleed(parent)` full-bleed decorative layer (`data-bleed` skips bounds probe), `dashBar`, `dash(parent,x,y,w)` dark dashboard UI mock, `whiteCard(parent,x,y,w,h,html)`, `bars(rows)`, `logoMark`, `person(...)` avatar+label, `sheet`, `notif`. Engine helpers: `$`, `svg`, `path`, `draw`, `IN`, `OUT`, `typeTo`, `countTo`, `cue(t,kind,gain)` (SFX kinds: tick click pop soft hit fail), `A()/T()` word times, `PIECES.name = (c) => {...}` with `c = {s, tl, p, a, b, i, T}` (`T('key')` = time of the `at` anchor word).
Add new reusable helpers to `kit.js` when you invent them (keep names unique).

## 5. video.json
`{name, format:"16:9"|"9:16", theme:"white"|"dark", voice:"af_bella", speed:1.02, tail:1.2, zoom:1, topR:0, botR:0, mx:56 (portrait) / 90 (landscape), motionblur:1, palette:{...}, colors:{bg,glowA,glowB,grid}, transition:"whip"|"slide"|"fade", scenes:[{piece, start:"word#n", at:{key:"word#n"}, trans?, explain?:[{text,at}] (max 3)}]}`
Word refs: lowercase, letters/digits only; `word#n` = nth occurrence (0-based; repeated words like "and"/"in" need `#n`). Word timing is ESTIMATED (no WhisperX), keep a 0.1-0.2 s lead.
Portrait safe area for content: x 54..W-54, y 150..H-300 (shorts UI). Probe fails if a visible (opacity>.6) element leaves it; decorative overflow goes inside `[data-bleed]`.

## 6. Pitfalls we already hit (don't repeat)
- tween with `immediateRender:false` leaves the element visible before its start -> use `FT`/`tl.set(el,{opacity:0},0)`.
- Swapping text labels: outgoing must finish BEFORE incoming starts.
- Word anchors that occur twice need `#n`; `follow#2` missing -> use an existing occurrence.
- First element of a scene must enter at `a+0.05` or the whip leaves a blank frame.
- Elements orbiting via onUpdate must have initial opacity 0 set at time 0.
- Low-res logos: upscale 4x + flood-fill background removal; crop wordmark parts; wrap in a white rounded card if needed.
- Jobs killed with the session: run renders with `setsid nohup`.

## 7. Reference level (study before every new video)
`cinema/examples/synthixx_books/pieces/b_pieces.js` (9:16, all kit patterns) and `cinema/examples/synthixx_flow/pieces/f_pieces.js` (16:9: persona, ring logo, orbit tiles, funnel, inbox UI, draft typing, app cards, WOW, follow-up rows, people, end card). `skills/awesome-opus5-5-videos/prompts` = 700 prompts for AI-made motion videos; `grep -il keyword` for ideas (UI morphs, camera moves, kinetic type).

## 8. Storyboard -> final layout: see skills/synthixx-storyboard/SKILL.md (examples/synthixx_voice)
`video.json "frame":"frame"` runs `PIECES.frame` once as a persistent layer behind all scenes (header, panels). Scenes then draw INTO the panels via `both(c, caption, (u,c)=>{...})`, which builds the same scene twice (`u.sk` sketch / final glass style) with `u.t/disc/box/ln/in/idle`. Use `"transition":"fade"` with it (scene wrappers are empty). Gotcha: engine `svg{position:absolute}` -> inline icon svgs need `style="position:static"`.


## Engine 3.2 additions (read before building)
- Always run `node cinema/make.mjs <dir> --dry` first: it checks the voice, anchors (a missing/ambiguous word fails here), safe-area bounds and prints duration + ETA. Then `--draft` for a fast half-res look, then the final render.
- Word anchors are now exact (ASR-aligned to the audio). Anchors tuned on old estimates may shift by up to ~0.3 s: if a scene errors "starts too close", pick a different anchor word or `#n`.
- Renders resume automatically from the chunk cache (`build/cache`); keep it unless assets changed. Run detached and poll.
- Pitfalls: never add `contain`/`will-change` to `#cam` or `.sc`; frame 0 must show the first scene (engine handles it); run `node cinema/doctor.mjs` if anything environment-related fails; `node cinema/golden.mjs` after any engine change.


## Engine 3.3 additions (all optional; defaults unchanged)
- **Captions:** `"captions":"karaoke"` (active word highlighted) or `"pop"`; object form `{"style","y","size","max","hi","upper":false}`. Sits above scenes, word-exact, never moved by scene drift.
- **New recipes** (theme-aware, 9:16 + 16:9): `title{title,sub}`, `list{title,items[],at:{i0,i1..}}`, `timeline{title,steps[{title,sub}],at:{s0..}}`, `quote{text,by}`, `cta{title,button,url}`, `logos{title,logos[assets files]}`. Anchor with `"start":"word"` (or `at.start`).
- **Helpers** in custom pieces: `CAMF.push(tl, el, a, b, {z,x,y})`, `CAMF.punch(tl, el, t)`, `morph(tl, el, fromEl, toEl, t, d)`.
- **Music:** `"music":"synth:bright|calm|tense"` (generated, ducks under voice) or `"music":"assets/track.mp3"`, `"musicGain":0.1`.
- **Languages:** `"ttsLang":"hi"` (Kokoro Hindi voices e.g. `hf_alpha`), `"rtl":true`, or your own recording `"voiceFile":"assets/voice.wav"` (any language incl. Urdu; timing ~120 ms accurate). Anchors accept unicode words.
- **Multi-master:** `node cinema/master.mjs <dir> --formats 9:16,16:9`. Built-in recipes adapt; custom pieces must use `PORTRAIT`/`LAY` to adapt.
- **Reference analysis:** `node cinema/analyze.mjs ref.mp4` -> cuts, pacing, palette, loudness + keyframes. **Assets:** put raw images in `assets_raw/`, run `node cinema/assets_prep.mjs <dir>`.
- **Checks:** video.json schema + unknown-piece errors, lint warnings (overlap, small text; `data-nolint` to silence), `--dry`, `--draft`, `node cinema/doctor.mjs`, `node cinema/golden.mjs`.
- **Scale-out:** `farm/` (distributed render), `saas/` (API + web editor), `desktop/` (studio app), `mcp/` (agent tools), `cinema/recipe.mjs` (recipe packs). See `docs/PHASES.md`.
- Keep scene gaps >= ~1.5 s between `start` anchors and keep content inside default margins (use `mx` >= 60 for edge-to-edge text).
