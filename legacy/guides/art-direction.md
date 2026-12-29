# Art direction (V6): colour, type, ground, captions, real assets, diagrams

Read at step 3, before the shots. The movement can be perfect and the film still look like a template: a flat
background, random colours, one default font, a caption band on top, a name said aloud with no logo on screen.
A viewer judges the look in the first frame, before any motion. Decide these five things first and write them in
the plan header: `Theme`, `Background`, `Assets` (+ `Captions` only when the user asked) (+ the fonts the theme names).

## 1. Theme: one look library entry, then make it yours
`assets/kit/themes.json` holds 14 looks: signal, mintlab, forest, cobalt, ember, noirlime, paperpress, sandsage,
arctic, graphitegold, indigoamber, sunrise, studiowhite, deepsea. Each one has colours, 3 backdrop light colours,
a font pairing, corner radius and a caption style, all checked for contrast. Match the `mood` tags to the topic and
the audience, not to the last film. Then change at least one thing for this story: the accent hue, the backdrop or
the display font. Fresh look per film. In code: `const T = themed('ember', { accent: '#5BE1FF' })`. A custom look
must pass `python S/scripts/theme_check.py <json> --theme <name>`.

**60-30-10.** About 60 % of the frame is the ground (bg, bg2), 30 % the subject (surface, ink), 10 % the accent.
The accent marks the ONE thing that matters now: the spoken key word, the live node, the price, the button.
An accent on everything is no accent. Use one accent; a second colour (`accent2`) only as a quiet partner.

**Contrast (WCAG 2.2, checked by theme_check).** Text on the ground ≥ 7:1 (video moves, so go above the 4.5 web
minimum). Muted labels ≥ 3:1. Text on the accent ≥ 4.5:1. On dark grounds, use a slightly lighter, less
saturated accent. Pure saturated colour on black vibrates. Never pure #000 on pure #FFF for large areas: use an
off-black and an off-white, as the themes do.

## 2. Type: a display face that carries the story
- Two families at most: a **display** face for the spoken key words (heavy, tight: tracking −0.02 to −0.04 em) and
  a **text** face for labels and UI. Add a mono only for code, numbers and data.
- Installed families (all SIL OFL, `fonts.ts` → `FONT`): Geist, Geist Mono, Space Grotesk, Sora, Unbounded,
  Manrope, Syne, Instrument Sans, Fraunces, Anton, DM Serif Display, Inter, JetBrains Mono, Bebas Neue, Instrument Serif.
  - Tech/AI: Geist or Space Grotesk + Geist Mono.
  - SaaS/fintech: Sora + Manrope.
  - Premium/night: Unbounded + Geist.
  - Story/history: Fraunces + Instrument Sans.
  - Loud promo: Syne 800 or Anton.
  - Calm lifestyle: DM Serif Display + Manrope.
- Weight in motion: display ≥ 600. No hairlines (< 300) on anything that moves: they shimmer and break up.
- Sizes for 1080 wide: words 42–86 px, one hero word in the whole film 140–260 px, captions 72–90 px, labels 30–44 px, never under 26 px.
- Kinetic type IS the narrative in modern promos. The key word of a beat can be the picture: big, centred, built
  letter by letter (`kinetic.tsx`). Then the caption steps aside (`hide` window).

## 3. Background: a designed ground, never a flat swatch
`bg.tsx` → `<Backdrop theme={T} kind=… focus={[x%, y%]} energy={0.3–1} />`. Every kind drifts slowly, has grain
against banding, and puts its brightest light behind the subject (`focus`), so the ground points at the hero.
| kind | looks like | for |
|---|---|---|
| mesh | 2–3 big soft colour forms orbiting (aurora / gradient mesh, the 2025-26 SaaS look) | promos, SaaS, AI, finance |
| studio | lit cyclorama: key light top-left, a pool of light under the object | products, devices, hero objects |
| edge | dark room, one coloured source leaking from an edge | night, dev, cinematic, dramatic beats |
| grid | perspective floor grid scrolling under the subject | data, dev, "systems" |
| paper | warm paper with fibre | history, story, editorial |
| dots | dot matrix around the subject, fading out | science, data, calm explainers |
A light↔dark flip is a strong beat change (problem dark → solution light, as in the reference promo).
Use `<Reveal at x y>` to grow the new ground from where the eye already is. At most 2 grounds per film.
Soft light is radial-gradient, not CSS `filter: blur` on big layers: those make Studio stutter on small GPUs.

## 4. Captions: OFF by default (V13). When asked: big, low-centre, in the theme, never a top band
Motion graphics carry the words in the picture; add burned-in captions only when the user asks for them.
`captions.tsx` → `<Captions theme={T} words={words} keys={['agent']} hide={[[a, b]]} />`. Short chunks: ≤ 3
words in 9:16, ≤ 5 in 16:9. Each word lands on its spoken frame, with a light blur rise.
| style | how the spoken word is marked | fits |
|---|---|---|
| center-pill | an accent pill behind the word being said | tech, AI, promo (the reference reel) |
| center-color | the word turns accent | clean SaaS, health |
| highlighter | a marker stroke grows under it | editorial, story, dev |
| box | the chunk sits on a surface card, the word in accent | loud promo, consumer |
| karaoke | unsaid words muted, said words ink | calm explainers, data |
| lower | small lower-third subtitle, keys in accent | cinematic, luxury, documentary |
| none | no captions: the picture's own kinetic type carries the words | music-led, title-led films |
Placement: under the hero (y ≈ 0.74 of the height), inside the safe zone, never over the focal object. When the
key word is already the picture (a kinetic title), `hide` that window. Two texts saying the same thing = noise.
Urdu/Arabic-script words switch the captions to rtl by themselves: right-to-left order, no tracking, no caps,
and ۔ ، ؟ end a chunk. Pass `font="Noto Nastaliq Urdu"` (or Noto Naskh Arabic, in `public/fonts`): the theme fonts have
no Urdu glyphs. `locale_check.py` fails the film until they are there.

## 5. Real assets: name it → show its real mark
- Every product, app or company the voice names appears as its **real mark**: `python S/scripts/logo.py <project>
  openai claude notion` → `public/logos/*.svg` + brand colour + credits. In the frame, `<LogoBadge slug color>`:
  a circle or squircle badge, the mark in its own brand colour, unaltered. Never recolour it into the theme, never
  stretch it, never redraw it. Use it for identification only.
- Not in Simple Icons → the brand's press kit (logo.py prints near matches) or a clean text badge with the name.
- Screens: a real screenshot (or a capture of a public page), framed as a `Slab` with an edge and a shadow, never
  a fake UI with invented numbers. Photos and B-roll: `media.py` (licensed).
- Objects have thickness: `Slab` (an edge lip, top sheen, a shadow that grows with lift), `LogoBadge` (cast and
  contact shadow, an edge light). A flat rectangle with a drop shadow reads as clip-art.

## 6. Diagrams: explain HOW, not THAT
A process the voice describes ("it plans, acts, checks, repeats") is a **diagram**, not 4 floating cards.
`diagram.tsx`: `Flow` (a → b → c, auto-ranked, edges draw, then dots flow along them), `Loop` (a cycle: a pulse
travels the ring, the live step lifts), `Stack` (layers build bottom-up). One diagram per film usually carries the
key idea. Build it over 2–4 lines: the nodes appear on their spoken words, the pulse moves on the verbs.

## 7. The reference bar
When the user shares a reference they like, measure ours against it before delivery:
`python S/scripts/bar_check.py ref.mp4 out/preview.mp4` reports pace (cuts/10 s), motion, fill, colourfulness and
palette, flags anything < 0.6× or > 1.6× the reference, and writes a side-by-side board. The reference sets the
**finish** (density, ground, type size, polish). It is not a layout to copy: keep this film's own idea.
`python S/scripts/shot_find.py "<meaning>" --lib <video-shotcraft dir>` finds a proven shot card (124, with demo
TSX) for a beat when that library is installed. Read the card and its exact demo before adapting it.

## 8. Smoothness: what reads as "stuck" or "glitchy"
Frame-by-frame measurement of a rejected film found 1-frame jumps 8–30× the median. They came from three causes:
1. A visible object starting from rest with an ease-out (full speed on frame 1).
2. A CSS blur switched on at a threshold.
3. A stop-start hold inside one move.

The rules:
- **From rest, ease in-out.** `stage3d.tsx` → `track(f, keys)` does this for you. Mark `'enter'` only on keys where
  the object arrives from off-screen or from invisible.
- **Ramp blur, never toggle it.**
- **Real motion blur only in the final render.** `FastBlur` is render-only by default; in Studio it makes small
  GPUs drop frames.
- Check: `python S/scripts/smooth_check.py out/qa.mp4` → ≤ 2 spikes (the planned cold cuts) and 0 freezes.

## Sources (checked 2026-12)
- Contrast ratios: [WCAG 2.2 Understanding 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) · [WebAIM checker](https://webaim.org/resources/contrastchecker/)
- Colour roles (one accent on calm neutrals): [Material 3 colour system](https://m3.material.io/styles/color/system/how-the-system-works) · [IxDF colour theory](https://www.interaction-design.org/literature/topics/color-theory)
- Dark grounds, desaturated accents: [Material dark theme](https://m2.material.io/design/color/dark-theme.html)
- Type roles and scale: [Material 3 applying type](https://m3.material.io/styles/typography/applying-type)
- Logos: [Simple Icons](https://simpleicons.org) (CC0 data; the marks are their owners' trademarks)
- Finish bar: a SaaS waitlist promo a user chose as the reference (studied frame by frame): mesh grounds light↔dark, kinetic
  word-by-word type with an accent box, real 3D icons and UI cards with blur, a cut every 0.5–1.5 s.
