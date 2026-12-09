# Premium, not flat: the numbers

"Premium" can't be checked; these can. Sources: 6 studied pro reels (Instagram motion-design accounts), the
remotion-motion-graphics skill, cinematic-camera skills, an earshot study of 39 motion videos, and our own built videos.

## What makes pro reels premium (common grammar)
1. **Few cuts, continuous transformation**: 4 of 6 reels had zero hard cuts. Things morph, the camera travels, or the background flips.
2. **One focal element at a time**, big, centred, breathing room. No busy grids.
3. **Words are spoken, not written**: 1–5 words appear on the voice (blur → sharp), one keyword restyled.
4. **The object IS the meaning** (a scale for loyalty, a ring for "system", an upload card for "upload").
5. **Real UI, real photos, real logos**, rebuilt cleanly. No fake dashboards.
6. **Light ↔ dark (or colour) rhythm** per beat; low-contrast grounds (no blue-cyan or purple-pink gradients); glow only on the ONE thing that is a light source. Anti-AI rules: `references/taste.md`.
7. **Motion blur on fast moves, then a hold**; numbers count, rings fill with good easing.

## Anti-flat contract (every frame)
| Layer | Minimum |
|---|---|
| Background | **Field** (drifting soft blobs) or a textured surface; never a flat fill alone. **Grain** 0.04–0.06 + **Vignette** 0.25–0.35 on top of everything |
| Objects | a material: **Paper** (light gradient + shadow), glass (blur behind + rim light), metal/plastic (gradient + specular). Contact **Shadow** under anything that "lies" or floats |
| Light | one soft key direction for the whole video; **LightSweep** across the hero on its big moment (max 2× per video) |
| Camera | **Camera** keys with motion blur for travel; **Parallax** background at 0.2–0.4 of the camera move; idle breathing ≤ 1.5 % scale |
| Scale | focal object 50–80 % of the frame width; text never the only thing on screen except the CTA keyword |

## Timing (30 fps)
| Thing | Frames |
|---|---|
| Word blur-in | 8–12, starts 2 f before the word is spoken |
| Small pop (chip, icon, tag) | 10–14, overshoot (**EASE.pop**) |
| Card / panel enter | 14–20 **EASE.enter**; exit 8–10 **EASE.exit** (exits faster) |
| Camera travel / morph step | 14–24 **EASE.move** |
| Hold after a beat lands | ≥ 15 (0.5 s) |
| Stagger inside a group | 3–5 per item, whole group < 15 |
| Something new on screen | every 2–3 s; first motion before frame 15 |
| Final hold | 0.8–1.2 s |

## Easing by purpose (never linear except tickers, progress, spinners)
arrive = ease-out (`EASE.enter`) · leave = ease-in (`EASE.exit`) · move across / camera = ease-in-out (`EASE.move`) ·
small pop = overshoot (`EASE.pop`) · fast UI = `EASE.snap` · things that land = squash keys (0.9 → 1.04 → 1).

## Transitions by meaning (vary; never the same 3× in a row; never fade-to-black)
| Move | When |
|---|---|
| morph | the next sentence is the next state of the same thing |
| travel | a different place/part of the same world |
| match | two different things share a shape (ring → coin → logo) |
| bg-flip | a turn in the story ("but…", the problem) |
| zoom | going inside / deeper |
| fold | object turns into a card (quote, note) |
| cut | a punch, max 2 per video |

## Text
- ≤ 5 words per beat, on the spoken word; one keyword restyled (accent colour, mono, marker highlight or underline).
- Put words in the free zone of that beat (they collide when objects grow). 9:16 safe zone y 240–1600, x 60–1020.
- Fonts: load them (kit `fonts.ts`); a fallback font on a hero word looks cheap.

## Performance (weak GPUs)
Blur small layers, not the whole frame, except during camera travel. Few `backdrop-filter`s. Deterministic only:
no `Math.random`, no CSS transitions; seed any noise.

## Avoid (generic AI look)
Disconnected cards popping in a void · slow zoom as the only camera idea · particles, confetti, lens flares, RGB split
as decoration · bouncy easing on everything · status pills and fake metrics · captions repeating the voice ·
emoji as icons · a headline band on top of every scene · fonts you didn't load.
