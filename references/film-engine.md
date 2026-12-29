# The film engine (`film/`): how a spec becomes a video

One folder per film: `spec.md`, `film.mjs`, `cues.json`, `audio/`, and `plate_*.py` with its `plates/` when there is 3D.
Everything on screen is `draw(ctx, t)`: a pure function of time, no timers, no state, no `Math.random` (use `hash(n)`).
Setup once: `python S/film/start.py doctor --fix` (Node, ffmpeg, Chrome, playwright-core, numpy); `--3d` adds Blender (350 MB, after the user's yes). It says what it could not install and how.
New film: `python S/film/start.py new <dir> --bpm 80 --dur 13.5` writes a spec to fill in, a `film.mjs` that already runs, `plate_hero.py` and `cues.json`.

## Build order (each step is looked at before the next)
1. **The strongest shot first**; if it is 3D it takes longest and decides the light and the palette. `python plate_cup.py --frame 3.5 --frame 7 --half`.
   Fix composition on these stills. Start the full plate in the background, then work on the 2D layer: missing frames show the nearest one.
2. **All shots roughly**, with `marks: [...]` in `film.mjs` (one time per state). `node S/film/render.mjs <dir> --sheet`, open `out/sheet.jpg`.
3. **Every handoff frame by frame**: `--strip 2.7-3.5`. Pops, a wrong layer for two frames and a jump in size only show here.
   Then the speed: `node S/film/render.mjs <dir> --scale 0.1 --subs 1 --out <dir>/out/draft.mp4` (15 s of work) and `python S/scripts/rhythm_check.py <dir>/out/draft.mp4 --pace` (and `variety_check.py <dir>/out/draft.mp4`: does one layout fill most of it?). It names the seconds where one picture stays too long.
4. **Sound**: `cues.json` from the spec's `sound:` lines → `python S/film/mix.py <dir>`.
5. Fix, then the whole film once: `node S/film/render.mjs <dir>`. Then `smooth_check.py`, `mix_check.py`, `motion_check.py`, and look again at a sheet
   taken from the finished mp4. Write what is wrong with frame times, fix, re-render only what changed. Two to four rounds is normal; none is not.

## film.mjs
```js
import { grid, go, track, spring, disc, roll, fonts, Plate } from '/lib/film.js';
const b = grid(80), cup = new Plate('/plates/cup');
export default { w: 1080, h: 1920, fps: 30, dur: b(18), marks: [0, .8, 1.5], plates: [cup],
  async load() { await fonts({ Geist: '/fonts/Geist-VF.ttf' }); await cup.load(); },   // fonts live in S/assets/fonts
  prepare: (t) => cup.ready(t), subs: (t) => 0,                                       // subs: at least this many sub-frames here
  draw(g, t) { /* back to front; every layer decides from t alone whether it exists */ } };
```
| Need | Use |
|---|---|
| a value over time | `track([[t, v], [t, v, 'drop']])`; zoom with `{ log: true }`; round a camera path with `smooth(fn, .12)` |
| one move | `go(t, at, dur, 'start')` → 0..1; a body that opens: `spring(t - at, 2, .8)` |
| the camera | `camera([[0, { x, y, zoom }], [b(3), fit(card, W, H, .8), 'punch'], [b(5), { zoom: 1 }, 'glide']])` → `cam(t)`: each move ARRIVES at its time and rests until the next; `punch`, `crash`, `whip`, `glide`, `push` |
| depth | `layer(g, W, H, cam(t), depth, () => …)` for each layer, far to near: .3 wall, 1 subject, 1.6 near the lens. Grounds that must fill the frame stay outside |
| run after a pointer; join two scenes; a hit | `follow(t => [px, py])` · `join(t, T, W, H, { how: 'whip' or 'zoom' })` → `{ a, b }`, a camera for each scene or null · `shake(t, at)` |
| how long and how | by weight: `go(t, at, ...WEIGHT.light)`, `.card`, `.heavy` |
| followers | `cascade(n, at)`: start times, uneven on purpose. One thing leads, the rest come 2-5 frames later |
| travel over 300 px | `arc(t, at, dur, from, to)` → `[x, y]` on a curve, never a ruler line |
| a heavy thing that sets off | `anticipate(t, at, dur)`: gathers 5 % the other way first |
| something to stand on | `import { ground } from '/lib/grounds.js'`; first thing in `draw`: `ground(g, 'halo', W, H, t, { tint, second })`. Near-white with one or two big soft lights that drift: `corners` (two lights across), `horizon` (light from below), `halo` (behind the subject), `beam` (a slanted band), `dots` and `grid` (a faint pattern in the light). `power` = more light on a beat, `shift: [dx, dy]` = follows the camera |
| words that land | `sweep(g, s, x, y, { size, family, weight, color, align }, t, t0, { accent, t1 })`: word by word out of a short blur, the accent runs through and leaves ink; `keep: true` keeps the colour, `t1` = when they leave |
| a card, a window, a screen | `sheet(g, x, y, w, h, { r, rx, ry, rot, tint, shadow }, (g) => …)`: white, thin edge, shadow in the tint; `rx`, `ry` lean it in space: settle them to 0. Draw inside from 0,0 to w,h |
| stop motion | `onTwos(t)` instead of `t`: 12 poses a second, no blur |
| words | `roll` (rises out of its own mask, leaves upward), `typed` + `keysOf` (inside a product's input), `wheels` (odometers, float digits) |
| liquid | `liquid(g, [[x, y, r], …])` then fill: balls merge. Arms = a chain of balls thinner at the root; give beads their own highlight |
| UI | `box` (squircle), `fillShadow` (contact + ambient), real words and numbers inside |
| a hole into the next world | clip to `disc(g, x, y, R)` and draw the next world in it, centred on the same object at the same size |
| graphics locked to 3D | `cup.project([x, y, z], t, W, H)` |

### Real things, fetched by the script's own words
Read the script and list every object, surface, place and brand it names; fetch those, build only what nobody gives away.
| Named in the script | Get it |
|---|---|
| a wall, floor, cloth, wood; a prop; a sky | `python S/film/assets.py find "wet cobble"`, then in the plate `pbr(name, size, tint=, wet=)`, `model(name)`, `s.hdri(name)`. Poly Haven, CC0, credits written for you |
| a person | `python S/film/people.py <film>/plates/mother --age 38 --hold umbrella`, then `who = person("plates/mother", s, loc=(x, y))`, `who.at("hips", t)`: real body, recorded walk, simulated clothes. Never model a person from tubes |
| the user's own app or site | `node S/film/capture.mjs https://their.site <film>` (`--desktop`, `--full`), or their screenshot: `capture.mjs shot.png <film> --box x,y,w,h,radius=card`. It cuts the screen into sharp, named, movable pieces; look at `index.jpg`. It never signs in (exit 3): ask for their own screenshot, private data covered |
| a well-known app (Claude, ChatGPT, Codex, Google…) | `film/apps.js`, see *Real apps* below |
| a logo | `python S/scripts/logo.py <dir> slack "google calendar"` → `/public/logos/slack.svg`: the true coloured mark (the user's file, SVGL, Simple Icons, then `--site`). Exact names only; for a MISS ask for the press-kit file, never draw it. Only in its owner's work or to name it |
| a sound, a track | `python S/film/sounds.py` |
Photographed surfaces also render faster than noise materials. Tint them to the film's palette, and give each a true repeat size in cm.

### Ready parts (`import * as P from '/lib/parts.js'`; see them: `node S/film/render.mjs S/film/parts --sheet`)
| For | Parts |
|---|---|
| the hero that changes shape | `morph([{ t, x, y, w, h, r, color }, …])` → `hero(t)`; each change is its own spring and the leading edge runs ahead. `inside(g, state, fn)` draws its content |
| camera | `view(g, W, H, { x, y, zoom, rot }, fn)` |
| phones and apps | `phone` (screen drawn in 393 x 852 points), `status`, `notice`, `row`, `button`, `toggle`, `bubble`, `browser`, `tile`, `cursor`, `finger` |
| a captured screen | `C = await P.captured('/assets/<name>')`, then `P.pieces(g, C, (name, i) => ({ dy, lift, a }))` builds the page from its parts, `P.cut(g, C.parts.card, { lift, zoom, hole: true })` lifts one out |
| windows and hands | `win` (opens out of its icon), `keys` (phone keyboard, English or `rtl` Urdu, same times as `typed`), `island`, `menu`, `carry` (drag one row to a new place), `glass` (blurs what is behind it; slow, one or two at a time), `liquidGlass` (clear, bends what is behind it at the rim; needs colour behind it, and `blur: 9` with a dark `tint` under words) |
| small life | `swap` (one word changes, the line closes up), `typing`, `reaction`, `tag` (a number riding on `plot`) |
| marks and data | `icon` (29 built in, or your own path data; strokes on with `u`), `badge`, `ring`, `bars`, `plot` (returns the pen's position), `reticle`, `orbit`, `drum` |
| paint | `stroke(g, pts, color, { w, u, press })` lays one stroke, `brush` at `tip(pts, u)` is the tool, `under(g, pts, { w, u, extra }, fn)` lets letters write themselves (use the path a hand takes; dots go in `extra`; draw the word whole once it is done), `along(g, frame(x, y, w, h, r), gap, fn, { closed: true })` repeats an ornament round a frame |
| words, pictures, ground | `para` (wraps; `rtl: true` for Urdu), `photo` (cover-fit, slow zoom), `windowLight` |
Parts are a start, not a look: change colour, size and content to the spec. If a part is on screen by itself for a second, the camera or the hero should be doing something with it.

### Whole shots (`film/shots.js`; see them: `node S/film/render.mjs S/film/shots --sheet`, not in the Claude app version)
An idea with its own frame, order of events, camera and rest, in the house look. You bring the words, the drawn things and the world; it works tall, square and wide.
| Shot | Say it when | Give it | Seconds |
|---|---|---|---|
| `touch` | someone acts, a decision | `text`, `answer` | 1.9-4 |
| `pullback` | it is bigger than you thought | `thing`, `others: [draw, …]`, `text` | 2.2-5 |
| `one-of-many` | this one matters | `item`, `text`, `count?` (40-200), `pick?` (from 0, row by row) | 2.3-5 |
| `pile` | burden, too much | `items: ['Rent', …]` (up to 9, the first lies lowest; they come round again until the stack leaves the frame), `under`, `seat?` (0-1: how far below the top of its square the stack sits) | 2.2-5 |
| `clear` | relief, solved | `thing` (what is left), `clutter: [draw, …]`, `text` | 2.5-5 |
| `two-truths` | before and after, us and them | `thing`, `text` (it breaks), `answer` (it holds), `holds?` (another drawing for the good side) | 2.4-5 |
| `word-acts` | a claim, a turn | `text`, `word`, `act?`: `'falls'`, `'grows'`, `'splits'` | 2-4 |
| `route` | a process, a journey | `thing` (the traveller), `items` (2-7 places; needs 1.2 s + .4 s each) | 2.8-8 |
| `through` | discovery | `near` (what is in the way), `thing`, `text` | 2.4-5 |
| `hand-over` | passing it on, proof | `thing`, `text` | 2.4-5 |
| `weigh` | a number that matters | `number`, `text`, `unit?`, `max?` (end of the scale) | 2.4-5 |
| `still` | feeling, an ending | `thing`, `text` | 1.6-8 |
```js
const F = play([{ shot: 'pile', dur: 3, items: ['Rent', 'Gas'], under: laptop }, { shot: 'touch', dur: 2.3, text: 'Pay', answer: 'Paid' }], { W, H, world });  // in load(), after the fonts
F.draw(g, t);  F.dur;  F.hits;   // hits = [{ t, sound }]: one recorded sound for each in cues.json
```
`world = { ground, ink, accent, paper, family, second?, weight? }`; `ground` is a name from `grounds.js`, `second` another soft light. A shot may bring its own `world`. A drawn thing is `(g, s, { t, i, color }) => …` round 0,0 inside `s` x `s`: use `color`, and draw real interface or a clean icon.
`cut` says how a shot begins: `'open'` (the hero before it grows into the next picture), `'dive'` (into that hero until it fills the frame) or `'hard'`; left out, they take turns.
With a voice, `cue: 1.6` puts the turning point (the touch, the pull, the hit) that many seconds after the shot begins: on its word. `pile`, `route` and `still` have none.
A shot of your own goes in the same list: `shot: { make: (o) => ({ draw(g, t), hero(t), hits }) }`, with `o.at` and `o.dur`.
Colours are `#rrggbb`. Urdu and Arabic are set from the right by themselves. A missing or wrong slot stops in `load()` with a message that names it.

### Real apps (`import * as A from '/lib/apps.js'`; in `load()`: `await A.load()`)
Claude, ChatGPT, Codex, Claude Code and Codex in a terminal, Google, WhatsApp, YouTube, Instagram, X, Gmail, Slack, Notion, a store page and a code editor, as they looked in December 2026, light and `dark: true`. Look at the app again before a big film. English, left to right.
```js
A.desktop(g, 540, 960, 980, (s, w, h) => APP, { W: 600, H: 760, url: 'claude.ai' });   // W 560-700 keeps words readable in a tall film
A.phone(g, 540, 960, 800, (s) => APP);                                                 // 393 x 852 points
const say = A.talk({ q: 'Plan a film', a: '1. **Open** on the oven.', at: .5 });       // typing, sending, thinking, streaming on one clock
A.chat(s, { app: 'claude', w, h, t, logo, ...say(t) });                                // or 'chatgpt'; phone: no w, h, but kb: { u, s: q, times: say.times }
A.codex(s, { w, h, t, title, projects: [['my-app', ['Fix it']]], q, a, u, files: [['src/a.ts', 3, 1]], rows });
A.terminal(s, { app: 'claude', w, h, t, log: [['you', '…'], ['say', '…'], ['run', 'Read(a.ts)'], ['out', '…'], ['del', '…'], ['add', '…']], rows });
A.google(s, { t, word, logo, q, n, suggest: [], open, results: [{ site, url, title, text, color }] });   // web page: add w, h
A.whatsapp(s, { t, name, msgs: [{ me, s, time, on, ticks }], writing, draft, n, press, kb });
A.youtube(s, { view: 'watch', video: { title, channel, img, len }, more: [], play, like });    // or view: 'list'
A.instagram(s, { view: 'post', word, who, img, caption, like, stories });                      // or 'story'; one line of caption
A.xpost(s, { who: { name, handle }, s: '…', n, img, like, replies });     A.gmail(s, { view: 'list', mails, mail });
A.slack(s, { t, channel, msgs, draft, n });     A.notion(s, { title, cover, blocks: ['# Head', '[x] done', '- item'], rows, checks });
A.store(s, { name, dev, icon, shots, u });      A.editor(s, { w, h, t, tree, tabs, file, code, n, marks: { 5: 'add' }, chat: { q, a, u } });
```
- Every call returns its places (`input`, `send`, `first`… with x, y, w, h). In `load()` draw once on an `OffscreenCanvas` at the moment you need, keep the place, and aim the camera and `P.cursor` at it.
- Film it like a product: start close on the field while the words are typed, pull back on send, never hold a whole window for more than 2 s.
- Logos: chat needs `claude` or `openai`, Google needs `google` (`scripts/logo.py`). Google and Instagram also need the wordmark file from the brand's press page. A missing one is a grey block and a message.

**An app that is not in the list.** Steps 2 to 5 are yours alone; ask the user only for step 1, or when it is behind a login.
1. The user's own screenshot or recording, cut with `film/capture.mjs --box`. Often enough, and the most faithful.
2. Else `capture.mjs` on the public page, signed out. Stop at a login, a bot check or a paywall.
3. Else official pictures: store listing, help centre, press kit. Compare two or three; note link and date in `spec.md`.
4. Measure (window size in points, margins, radius, type size, colours by pixel) and write one function in the film's folder in the same shape: it draws what is passed in and returns its places.
5. Put reference and drawing side by side at full size, and fix until they match at film speed (three rounds at most).

**Honest use.** Show only what the app really does, with the user's own words. No invented results, numbers, reviews or ranks, no login, payment or password screen, no hint that the brand endorses the film. A concept is labelled as one.

**Motion blur is automatic**: 1 to 16 sub-frames per frame depending on how much changes, averaged in linear light. Never fake it with a blur filter.

## Real interface and a 3D stage (`film/ui.js`, `film/stage.js`)
An `.html` file (`<film>/ui/`) laid out by Chrome, on thick slabs under soft light. The film says `live: true` and `prepare: (t, q) => S.prepare(t, q)`; the header of each file shows how. Example: `film/stage-demo/`.
State comes only from t. Chrome 157 or newer; an older one takes pictures of the interface instead, slower. three.js comes with `start.py doctor --fix`.

## 3D plates (`film/plate.py`, Blender Cycles)
`Stage(size, samples)`, `lathe` (cups, bottles, knobs), `tube`, `box`, `ball`, `Liquid` + `rings`, materials (`ceramic`, `brass`, `steel`, `glass`,
`material(...)`, `bumpy`), `sun` + `sky` or `softbox`, `camera(lambda t: Orbit(...))`, `animate(obj, fn)`, `still(...)`, `track(name, fn)`.
Objects: `phone3d(screen.png)`, `slab(..., face=image_material(png))` for cards, tablets, packs, `coin`. A picture for a face comes from a one-frame film (`--still 0`).
Light in one call: `window_light(s, turn=…)` (sun, window bars, leaves), `studio(s)` (softboxes, seamless sweep, black flags: metal, glass, products),
`overcast(s)` (streets, rain), `dusk(s)` (one lamp; 32+ samples). Match the 2D ground to it so the hole between the worlds is invisible.
What made the cup look real, in order of effect:
1. **Shadows from things outside the frame** (a window frame, leaves): `visible_camera = False`. Light with a shape is what a render lacks.
2. **Real dimensions, a macro lens (50-65 mm) and a very open stop** (f/0.5-0.8 when 1 unit = 1 cm), focus on the nearest edge.
3. **Micro relief and a slight tonal drift** on large surfaces (`bumpy(..., stain=…)`), rounded edges on everything.
4. **Evidence of use**: froth at the wall, two spare cubes, a spoon half out of frame.
5. **A cool weak sky against a warm strong sun**; exposure up until the table is light, not grey.
Cost: a 2014 GPU (GTX 970) renders 1080x1920 at the default 12 samples in 5.7 s a frame, 8 s of film in about 25 minutes. The first line it prints names the GPU it found.
On a CPU pass `size=(720, 1280), samples=6`: 12 s a frame on 4 cores even at 3 samples, because the denoiser is the slow part. 3 samples tear thin edges, 12 look like 512; dark scenes need 64+.
Equal `box` and `ball` parts share one mesh, so build streets from many small parts: 2,000 of them take seconds. Render one plate at a time. Tested and rejected: EEVEE (slower, breaks on
older GPUs) and Three.js (60 times faster, but flat). Call `still(...)` on everything that does not move. A stopped render resumes.

## Sound (`cues.json`, `film/mix.py`, `film/sounds.py`)
- Music first: `sounds.py music --bpm 70-90`, then `sounds.py grid <id> --at <second of the biggest change>` gives the `from` that puts the drop there.
  A quiet intro under the first 3 s makes the drop land.
- More choice: `python S/scripts/audio_assets.py --music` lists six slow CC0 beds (60-75 BPM) and `--find` searches 320 more effects.
- One recorded sound per visible event, on its contact frame (`t` = its loudest moment). Match the material: china rings, wood knocks, tea plops.
- Air (a swish) only when the whole frame changes, at -21 to -28 dB; none on small moves.
- A rising `semi` on repeated ticks; never the same take twice within 2 s. Levels are in `mix.py --help`.
- With a voice, put it under `"voice"`: the bed drops 14 dB while it speaks. Time the shots to its `words.json`.

## What went wrong before, and its fix
| Seen on the sheet | Do |
|---|---|
| a splash that looks like polka dots | connect the beads: 4-5 balls per arm, tips 34-54 px, roots thin; tiny loose drops only outside |
| a digit wheel that smears to a grey block | over 1 digit a frame nothing is readable: turn the last wheel slower (it only has to leave and land on the right digit) and let carries take 3 frames |
| `4:60` for a frame | tens of seconds are a wheel of six: `{ v, base: 6 }` |
| a falling thing that seems to jump out of the ground | give it the speed it has at contact: `v = sqrt(2 g h)` for the height it left the frame |
| the tea turns pink or metallic at a low angle | less coat, more roughness (.16), subsurface .45: a milky liquid does not mirror the sky |
| two frames of the old world under the new one | end each layer on the exact frame the next begins; look at the strip |
| the hero is gone for a few frames in a handoff | draw it once, on top of both worlds, on one path from its old place to its new one; only a `--strip` shows this |
| a person who looks like a ghost or a doll | `people.py`; and let the hero cover the head (an umbrella over the shoulder, a door, a crop at the knee) |
| small text on an empty card | the camera or the part grows until the focal thing is 45-90 % of the width |
| a grey slab across a 3D shot (every check passed it) | a prop waiting for its cue was parked between the camera and the set: park it behind or far above the camera, and look at a strip of the shot, not one still |
