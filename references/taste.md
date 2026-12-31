# Taste: why a frame looks "AI-generated", and what a designer does instead

Read at step 3 (Look) and again at step 8 (QA). A viewer who has seen a thousand AI promos spots the tell in one frame.
The tell is not the motion. It's the colour, the light and the type.

## The tells → the fix
| AI tell | Why it reads as AI | Do instead |
|---|---|---|
| Electric blue + cyan, or purple → pink gradient | default of every generator and template | the brand's own hue, or one the subject gives, and another one in the next film; near-white ground, near-black ink |
| Big radial glow behind everything (bright centre, dark corners) | "spotlight on void" — no real room looks like that | near-white with one or two large soft glows of ONE hue, off centre or along an edge, drifting slowly, no dark corners |
| Neon glow / bloom on text, lines, dots | light without a source | glow only on things that ARE light (a screen, a lamp, a laser line), max one per frame |
| Pure white text on pure black, or saturated colours everywhere | screen defaults | near-black ink on near-white, ONE saturated accent, the rest neutral |
| Two accents fighting (blue + pink, cyan + magenta) | complementary neon = gaming/AI | a second tone is a lighter tint of the same hue |
| Everything centred, same size, glass cards on a flat or dark void | template layout | type contrast, real interface pieces large enough to read, thin edges, soft shadows. Glass is right only over a real defocused wallpaper that shows through it (`bg.tsx` `<Wallpaper>`, `references/design-styles.md`) |
| Mesh gradient of several colours churning behind the text | a stock template | one hue, large shapes, a slow drift |
| Paper, wood, cloth, drawn props or a serif headline nobody asked for | craft pastiche, old-fashioned | the house look (`design-styles.md`) |

## Rules for the kit
- Of the `LOOKS`, start from the light `porcelain` and give it this film's hue.
- `ShaderField`: background only, low contrast (pass shaded/near-bg colours); never as the hero.
- Before QA: look at the middle frame in greyscale. If the only thing that makes it interesting is colour/glow, the design is weak.

> With an approved `spec.md` (film engine), the spec decides: a floating word, a caret inside a product's input, a hole that opens into the next world or a
> bracket that acts as a focus reticle are fine when the story needs them. The list below is about defaults nobody chose.

## Never ship (delete the element; don't justify it) — `scripts/film_lint.py` catches the mechanical ones
1. **Page chrome / HUD**: a film or brand name in a corner, tracked-caps labels, counters ("01 / 04", "STEP 2"), timecodes, fps/resolution text, progress bars, corner brackets, scene labels over a shot.
2. **Deck layouts**: a held left headline block with media on the right, a kicker above a headline, title-then-content, header/body/footer.
3. **Generic web-component UI**: a rounded card with a status dot and "label · $value", skeleton bars, "Good morning" cards, invented names or numbers where real ones exist.
4. **The topic's first association** (a rocket for "launch", a shield for "security", a brain for "AI", a glow for "fire").
5. **Invented proof**: stat walls, a stat slide (big centred number over a small label) with an unsourced number, on-screen disclaimers.
6. **Slogan copy**: one-word-sentence triplets, "Not just X. It's Y.", "Unlock", "Meet X", "the future of".
7. **The last film again**: its hue, objects or chain of changes reused; a giant cropped word, texture inside the letters, a colour flood or circle wipe between every beat, a headline typed with a caret.
8. **A flat swatch per scene, or a small card on a void** (a 0.3 W object on empty ground for a 1 s read); `fill_check.py` measures it).
9. **A pinned object**: the same pill or dock at the same coordinates through 3+ shots.
10. **A web-footer ending**: logo + tagline + button + URL, or any end card held past 1.4 s.
11. **Self-certification**: "looks great" with no `NOTE.md`, no quoted check numbers; a film nobody looked at.

## Flat promo → a world (V11 M7, `depth_check.py --profile ui-promo`)
Two benchmark promos were judged flat. Both were UI mockups sliding over a still gradient.
Measured, pro UI reels move the whole picture in 42–78 % of samples and part their layers in 69–94 %; those two moved
in 17–19 % and 36–46 %. What changes the numbers and the look:
- **A ground that moves.** The glow drifts by itself and follows the camera; a field of fine dots or lines, or a real photo
  out of focus, shows the travel best.
- **One camera that always travels** in `Stage3D` (`track()` keys, `DollyThrough`, `SpaceTour`, `DeviceHero`): push,
  orbit, rise. A cut lands on a moving camera, never a locked one.
- **At least three planes at different speeds**: blurred foreground object, the hero (device in perspective, `ry`/`rx`
  ≠ 0, a real contact shadow) and the far ground. The near plane moves fastest.
- **One light**: a wide soft shadow under the hero in the film's hue.
A deliberate flat 2D frame (a quote, a face) is still allowed for a beat; the gate counts the film.

## The default mind (run on the PLAN, step 4)
Slop is what comes out when no decision was made. Each of these is fine if you chose it for a reason you can say in one
sentence about THIS film; otherwise redesign:
| Reach | Notice-it question |
|---|---|
| a page, not a picture (headline + sub + device) | would this frame work as a slide or a website hero? |
| showing everything with equal weight | what is the ONE thing? what did I leave out on purpose? (Weight budget) |
| states, not events (things fade in and hold) | what moves, what does it cause, what changes? |
| premium pastiche (near-black, radial glow, gold spark, serif italic, tracked caps) | is the ground dark because the story is, or because dark feels expensive? |
| a picture under each noun | does the picture have its own job apart from the sentence? |
| effects as quality (a new technique every shot) | which effect does the idea need? delete the rest |
| minimalism as a hiding place (small thing on black, long holds) | empty because the idea wants silence, or because I didn't build the world? where is the screenshot frame? |
Self-check: swap the logo/topic and colours: is this the same film I'd make for anything else?

## When the "tell" is right (taste is conditional)
| Usually a tell | Works when |
|---|---|
| centred still end card | it follows sustained motion, echoes the opening, arrived by cause, 0.6–1.4 s |
| soft glow | it is the ground's one hue, large and slow, or a real light source |
| dissolve / blur transition | it copies a real gesture (focus pull, whip) or the dissolve IS the meaning (fading memory, privacy) |
| hard colour flip | the colour change is the story beat and an object carries across the cut |
| centred line on a flat field | paced to a voice at speech rate, the type never jumps, and a second visual voice adds wit |
| a number counting up | the number is the real point and its size matters, tied to a cause |
| fade to black, calm ending | the story is calm and the film breathed throughout |

## Quick check (step 8)
- [ ] near-white ground, one hue, not the last film's; no blue-cyan or purple-pink by habit
- [ ] glow in the ground or on a light source, never on text or lines
- [ ] near-black ink, one accent, text contrast ≥ 4.5:1 over the glow
- [ ] the frame still reads in greyscale (type contrast + layout carry it)


## Independent critique and evidence-led repair

Watch the complete encoded MP4 with sound before pausing. First write what the film actually communicated in one sentence. Then review at delivery size, phone size and full resolution. Every criticism must point to a frame/time and describe something visible; "make it premium" is not a repair.

Score the existing critic categories with evidence: opening clarity, mute test, originality, focal hierarchy, story continuity, depth/composition, motion, typography, sound and payoff. Add human notes for brief fidelity, emotional fit, material/light quality and finish. Automated scores are diagnostic; they do not replace a human decision.

Severity:
- **Blocker:** wrong facts or words, broken export, unreadable essential copy, missing scene or severe brand violation.
- **Major:** unclear message, broken hierarchy, distracting motion, poor continuity, masked speech or obvious visual mismatch.
- **Minor:** local spacing, timing or finishing refinement.

Every repair names category, frame/time, visible cause, concrete fix, severity and regression checks. Fix the cause; do not hide weak art direction by adding more glow, movement, grain, contrast or effects. After repair, rewatch the entire film because a local fix can damage continuity.

Do not let the model that created the film be the sole judge of its quality. Use a fresh blind review and, for meaningful creative-quality claims, a human reviewer. Keep baseline and candidate arms hidden until the reviewer records a choice.

Only turn a critique into a craft-learning candidate when it is specific, evidenced and testable. Project and brand preferences stay scoped. General craft lessons require human-review evidence and baseline/candidate comparisons on at least two independent briefs. The craft-learning ledger proposes changes; it never edits core skill guidance automatically.
