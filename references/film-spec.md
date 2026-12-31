# The film spec: ask, find the film, write it down, then build

A line like "premium 15 s promo, smooth, modern" leaves every decision to the model's defaults, and defaults look like AI. A spec
removes those decisions: how big, where, which colour, on which beat, along which curve, born from what. Two people building from
the same spec should end up with nearly the same film.

## 0. Ask first, once, with your guesses filled in
Before any design, read what the user already gave (the line, link, files) and run `start.py machine`. Then send ONE message with only the open questions, each
with your guess, so that "yes" is a full answer. If your tool can show choices to click, use it (at most four questions, your guess first). Never ask what they
already said; never ask twice. If they do not answer or say "you decide", take the guesses and tell them which.

| Question | Guess when they are silent |
|---|---|
| **Who is it for, and what goes wrong for them today?** One person, one moment | the most common user of that kind of product |
| **2D, 3D or a mix?** Say what each costs on this computer (`machine` gives the minutes) | what `machine` answers; 2D for software |
| **Where will it run, and how long?** 9:16 Reels, Shorts, TikTok · 16:9 YouTube, website · 1:1 feed | 9:16, 15 s; a website or launch film 16:9, 20-30 s |
| **Which style?** Always asked first, with the picture `assets/styles.jpg` and the two or three that fit (`design-styles.md`), or a video they like | style 1 in the brand's own hue |
| **What real things may I use?** Link, screenshots or a screen recording, logo file, photos, one true number and its source | their public page and logo; no invented numbers |
| **Voice or words on screen, and in which language?** | words on screen, music, no voice; the user's own language |
| **How should it feel, how fast?** Two of warm, funny, calm, bold, playful, precise | warm and precise, lively |
| **What should people do at the end?** | the name and one line |

A software product or explainer: `references/saas-video.md` first. An app on screen (Claude, ChatGPT, Codex, Google, WhatsApp...): `film-engine.md`, "Real apps".
A user who wants to write it all down can fill in this page; only line 1 is needed:
```
MY FILM
1. In one sentence, what is it?                     6. Feeling (pick two), speed: fast / medium / calm
2. The person, and what annoys them                 7. A video I like, and what I like in it
3. The good moment: what we see when it works       8. Never show
4. Real things: link, logo, screens, photos, number 9. Where it runs, how long, 2D or 3D
5. Words that must appear, exactly                  10. At the end people should...
```

## 1. Find the film (before any numbers)
Write eight short blocks: **Person · Pressure · Turn · Proof** (real things only) **· World** (six choices, below) **· Pictures** (12-18 short lines, one per new picture) **· Sound · Last frame** (it answers the first).
1. **A small human problem inside a thing people know.** Not "our app has reminders" but one person, one object, one pressure: an email sent to the wrong
   person, running late for mum, a bag that must fit. The product's feature is the way out. If it works told in one sentence at dinner, it works as a film.
2. **Choose continuity for the story.** Linked: carry an object, person, place, sentence, colour, sound or action through the shots when it strengthens the idea. Episodic: use independent scenes, contrast, time jumps or separate examples, held together by a film-level theme, sound, colour, typography or rhythm. Do not invent a carrier just to satisfy a rule. For V2 plans, write Continuity: linked or Continuity: episodic — <the unifying thread>.
3. **Three ideas of different kinds, keep one.** An object's journey; a day compressed; a machine that builds the answer; the thing seen from inside; a map that becomes a place;
   words that act. Reject the first association (a rocket for launch, a brain for AI), and whatever your last film did.
4. **One shot people would screenshot**, in any medium: spend half the work there. 3D only if the story wants a place or a surface and the computer can carry it.
5. **Few words, small, never always in one place.** A hook of 2-5 words, the name, one line; some shots have none. Everything else is picture (`visual-devices.md`, "Words in the picture").

**World = six choices:** ground, material, type, camera, law of motion, sound family. Default: the modern house look of `design-styles.md`; a craft world (paper, paint, clay) only when the
story or the user asks. `python S/scripts/memory.py` remembers the last films: the hue, light, objects, camera and idea must be new, unless it is a series.

## 1b. The storyboard is the film, blocked out
Nothing is drawn twice. Put plain bodies in their true places into `film.mjs`, with `marks` (two or three moments a shot), then:
- `python S/film/board.py <film>` → `storyboard.png`: each shot's first, middle and last picture with seconds, camera, sound and meaning. `--shot S4` = one card again.
- `--thumbs` → `out/thumbs.png`: hook, turn and ending in three arrangements each, small and grey. `film.mjs` reads `film.option` (0, 1, 2) for them; choose, then delete the other two.
- `--animatic` → `out/animatic.mp4`: the same pictures at their real times, with the sound there is.

If the user sends a photo of their own pencil sketch, that is the storyboard: keep its panels, order and words, and ask only about what you cannot read.

## 2. The header
| Line | Holds |
|---|---|
| `Length` | `15 s · 1080x1920 · 30 fps`. 30 fps with true motion blur, 60 for dense UI |
| `Story` | one sentence, no adjectives |
| `Continuity` | `linked` (default; shot-to-shot Handoffs) or `episodic — <unifying thread>` (independent scenes with justified cuts) |
| `Thread` | optional in episodic mode; in linked mode, name the carrier and its states or what it does |
| `World` | the six choices, one line |
| `Pace` | how many new pictures, or `calm because ...` |
| `Grid` | BPM, beat length, the track, the `from` that puts its drop on the biggest change, which second that is |
| `Look` | each colour as hex with its job, ONE accent, where the glow stands, one clean sans, weights, tracking. Light unless asked |
| `Real` | what is captured, photographed or path-traced, with real dimensions; where logos, screens and photos come from |
| `Never` | this film's bans: name the defaults you feel coming |

## 2b. The sheet
Between the header and the first shot. Most of the strong prompts we studied spend a fifth or more of their words here: the object, the light, the depth and the laws of motion are fixed once, so no shot has to guess them.
```
## Sheet
- Style: liquid glass
- Build: glass disc 270 px, rim 54 px bends the picture behind it, light edge #FFFFFF, shade #1E183C at 22 %, squeezes 6 % when tapped and is round again in 0.3 s
- Light: from 10 o'clock, shadow 16 px down and 60 px soft; only the rim shines
- Layers: far colour shapes 0.3 · middle the disc 1 · near two drops out of focus 1.6
- Motion: arrive 0.36 s, land 0.18 s with 4 % overshoot, leave 0.2 s
- Sound: wet clicks and glass, never a whoosh
```
`Build` needs three sizes and two colours, `Layers` and `Motion` three numbers each. An edit of real footage has no sheet. A whole one in use: `examples/specs/studio-liquid-glass.spec.md` (not in the Claude app version).

## 3. The shots
`### start-end · Name`, no gaps. One shot per sentence, or per few sentences that belong together; one new picture per sentence, all equally long, is a slideshow.
```
### 1.50-3.00 · The ledger
- Says: The shopkeeper writes his accounts by hand every night.
- Cards: S2
- Means: his day ends hours after the shop does
- Frame: top-down
- Picture: ledger 900 -> 980 px wide at y 1000; pen 420 px; lamp pool 700 px, upper left
- Moves: lead the pen writes a line (0.36 s) -> follow a shutter's shadow drops 3 f later, the lamp dims 5 f later -> rest while the camera pushes on
- Camera: push 1.00 -> 1.08
- From: the lamp of the last shot, same place, same size
- 2.25 b3 the shadow lands · `drop` 0.36 s · by: the shutter outside · sound: shutter
```
The weak version, "a man writing in a register, cinematic, premium", repeats the sentence and has no frame, no cause and no reason to exist.
- `Says:` its lines of `script.txt`, word for word and in order: what the voice says or what the shot tells. A long sentence may run on into the next shot. `none` when nothing is said. Whether they stand on the screen, where, how small and how they move is decided in `visuals.md` under `Words`.
- `Cards:` the cards of `visuals.md` this shot shows, `S2, S3`. A sentence is not a cut: two or three cards may share one running shot, but each of them changes the picture.
- `Means:` what the viewer should understand. Here weak films fail: if it is the sentence in other words, think again.
- `Frame:` the kind of picture, a new kind each time where you can: `macro` one detail, 80 %+ of the width · `full-bleed` a place, edge to edge · `off-centre` the subject at a third,
  real space beside it · `top-down` things on a surface · `split` two halves, one event in both · `grid-of-many` 20+ of the same · `small-in-wide` a small subject in a big world · `through` something near the lens,
  the subject behind · `path` a route that leaves the frame · `in-hand` held or used · `type-only` words that act out their meaning · `headline-over-object` once per film at most.
- `Moves:` one thing leads and has a cause; followers start 2-5 frames later, unevenly; then the lead rests while something else keeps moving: write what.
- `Camera:` a name from section 4, chosen by feeling, with its value at the start and at the end of the shot: `push 1.00 -> 1.08`. Only `still` has none.
- `Picture:` sizes and places in px or % of the frame; the thread with its start and its end, `620 -> 940 px`. The subject covers 45-90 % of the width, unless the `Frame:` wants it small.
- `From:` what in the last shot this grows out of (same thing, same place, same size), or `Cut:` what carries across (a sound, a colour, a direction, a word).
- every event names its cause (`by: the tap`) and is new: "it moves a little", or the same line twice, fails.
- events: `- 0.75 b1 what happens · \`curve\` duration · sound: what`.

**Pace, on slow music.** The music may be slow; the picture is not. Small landings sit on sixteenths, a new picture comes every beat or beat and a half, the ground or the place changes on a bar.
**Always moving.** From the first frame to the last something moves: the camera, the ground, a neighbour, the light, a word being typed. A picture that stands still for a second or two loses the viewer, most of all at the start.
A feeling, not a limit: a lively 2D or UI film has about 14-20 new pictures in 15 s and one clear hit a second; a 3D film has 4-5 long travelling moves. The story decides; no film has to match a number.
**Fast = short moves that overlap,** not everything moving faster. A move is over in a quarter to half a second, then that thing rests while something else goes on. Start the next move when the last is about two thirds there. A digit rolling or a shadow arriving counts as an event; a drifting camera does not, but it keeps the picture alive between two events.

## 4. Curves and camera (the names `film.js` knows)
| Name | Feels like | Use | Length |
|---|---|---|---|
| `start` | struck: a third of the way in one frame, long brake | type rising, flashes | 0.28-0.4 s |
| `drop` | weight: gathers, peaks, brakes longer | things that land, holes that open, dials | 0.28-0.5 s |
| `move` | travel | long paths | 0.4-0.75 s |
| `push` | shoved, coasting; overlap several | lists, scrolls | 0.4-0.6 s |
| `spread` | liquid: fastest as it stops, recoils 10 % | splashes, floods | 0.35-0.5 s |
| `pop` | 117 % in 3 frames, home in 7, no wobble | badges, ticks | 0.3 s |
| `leave` | accelerates out | exits, always | 0.12-0.2 s |
| `spring(hz, damp)` | a body with mass: cards and windows 3.2-4.5 Hz, small parts 5-6 Hz, damp .75-.85; heavy or calm things 1.7-2.6 Hz | UI that opens | - |
| gravity | `y0 + ½gt²`, one small rebound | everything that falls | - |

Choose the camera by what the viewer should FEEL. `Camera:` starts with one of `punch crash whip glide push follow still`, then the end frame (what fills it, how big):
| Feeling | Camera (`camera`, `layer`, `follow`, `join` in `film.js`) |
|---|---|
| look here, now | `punch` 0.45 s to `fit(element)`, then a slow push on |
| shock, a joke, a deadline | `crash` 0.25 s, then a slow drift, `shake` if something hits |
| "meanwhile", another place | `whip` or `join(how: 'whip')`: both scenes run the same way at the same speed |
| into the thing | `punch` until the element fills the frame, the next scene is already inside it; or `join(how: 'zoom')` |
| on to the next thing, no fuss | `glide` 0.7 s |
| using it, being guided | `follow(pointer)`: the frame runs after the cursor, closes in when it presses |
| thought, tenderness, awe | `push` 5 s, almost nothing else moves |
| let the picture act alone | `still`: the camera waits, the things in the picture do not |
| depth in any of these | draw far, middle and near with `layer(…, depth)`: .3, 1, 1.6. One scale for all is a flat zoom |

## 5. When there is a reference video
Do not guess it: measure it. `ref_study.py` for the sheet and numbers, `rhythm_check.py --pace` for its speed, then
`ffmpeg -ss <t> -t 1 -i ref.mp4 -vf fps=15,scale=270:-1,tile=5x3 strip.png` for each handoff. Write a spec of what you SEE, with
times. Then keep its grammar (rhythm, how states hand over, how close the camera is) and replace its subject, words, brand and
composition. A spec someone sells or shares under their name stays out of public repos: learn how it is written, write your own.

## 6. Check, show, build
`python S/scripts/spec_check.py spec.md --strict` must PASS (it reads `script.txt` beside the spec); read its notes. It proves the spec is complete and exact, not that the idea is good: read it once
as a viewer and ask whether you would watch it twice. Then show the user the story, the sketch and the shot list in their
language, in a few lines, and wait for their yes. After it, the spec wins over every default in this skill.

When the film is finished, correct the spec to match it (times, sizes, what changed while building) and check it with
`--cues cues.json`. That corrected spec is a prompt that reproduces the film: it is a deliverable of its own.
