# EffectCraft look library: 14 templates, including one original premium flagship (owner 2026-12-13: "every video must look different")

`editorial-cream` (DXtv, built earlier with `kit/ec_kit.jsx`) + the 12 reference-based looks and the original `impossible-worlds` flagship (built with `kit/ec_core.jsx`).
Each template folder has `SPEC.md`, `template.json`, `look.jsx`, `script-contract.md` and `asset-sheet.prompt.md`. The 13 reference-based looks have proof stills; `impossible-worlds` is a new prototype and is not proof-rendered yet.

| template | reference | family | energy | mood | best for |
|---|---|---|---|---|---|
| `editorial-cream` | DXtv0xbEcFD | calm-light | medium | print-editorial cream sheet, orange key, barcode + crops | origin stories, first-of-its-kind inventions, characters |
| `peach-window` | DdJiMetSQ1t | calm-light | calm | warm, human, reflective; owner-approved 2026-12-11 | creator / mindset lessons, founder stories, soft explainers, anything emotional |
| `ink-one-take` | DcL6By1z4QE | calm-light | calm | elegant, intellectual, one continuous world; the least cut-driven look | science / history / biography stories, ideas, quotes, 'the mind of ...' films |
| `paper-line` | DQJpPf9Dyy- | calm-light | medium | clean, trustworthy, data-led; the camera travels down one long page | money / business / how-it-works explainers, numbers and comparisons, timelines |
| `lime-cut` | DX_iGShgfL0 | hype-light | high | techy, confident, fast; two worlds switched by a hard cut | tech / AI / numbers explainers, product breakdowns, 'how X works' |
| `studio-white` | Da0DayIpsie | calm-light | medium | clean, modern, product-grade; quiet confidence | productivity / AI / focus / clarity topics, SaaS and tool films, 'how to think' lessons |
| `lilac-before-after` | DfjAVFjKMhj | calm-light | medium | soft, tech-product, transformation; a fixed layout for the whole film | before/after, transformation, 'raw to result', glow-up, tool or editing demos |
| `hype-mint-black` | DbYVAiyphBu | hype-light | high | loud, punchy, social; overshoot allowed, whooshes on cuts | hot takes, lists, 'stop doing X', growth / creator / marketing hooks |
| `colour-fields` | DaFpCXMTmnc | hype-light | high | cinematic, dramatic, relentless: a cut every ~0.6 s, background colour changes EVERY card | biography / drama / 'he said no' stories, founders, rivalries, big turning points |
| `mono-noir` | DRhMbt3icun | dark-noir | high | serious, intense, aspirational; alternating black and grey worlds | discipline / mindset / business lessons, conflict and war stories, anything with many symbols |
| `grey-gobo` | DWbRdy8CUOf | product | medium | premium product / brand breakdown; light itself moves | product and brand breakdowns, ingredients / parts explainers, lifestyle and beverage-style stories |
| `silhouette-noir` | Da6iof3oWAl | dark-noir | calm | still, psychological, premium; energy only from type and small pops | psychology / money / decisions / 'inside your head' topics, 3-point lessons, lists |
| `raw-vs-edit` | DXpQrrFCP-6 | showcase | high | showcase / portfolio; the smallest and fastest events (4 f settle) | editing-service and design-service reels, portfolio showcases, before / after pitches |
| `impossible-worlds` | original flagship | surreal-editorial | escalating | bright ivory architecture, tactile miniature worlds, forced perspective and scale reveals | invisible systems, AI concepts, productivity, business processes, transformation and big-picture explainers |

## Original flagship routing
Use `impossible-worlds` when a script benefits from scale contradiction, miniature interaction, a cutaway world or an impossible physical metaphor. It is not a mandatory default and must not be selected just because it looks impressive. Read `references/retention-director.md` before planning.

## ROTATION RULE (read before choosing; there is NO default look)
1. **Never the same look twice in a row, never a "house look".** Cream is one template of thirteen, not the default. Before planning, read the channel's video log (`look:` column) and the last 5 looks used.
2. Pick from the table by topic + mood, then drop any look used in the last 3 videos of that channel. If two candidates remain, take the one whose FAMILY (calm-light / hype-light / dark-noir / product / showcase) differs from the last video.
3. A series (e.g. Inventions x30) cycles all 13 looks; one look may appear at most 3 times per 30 videos, never twice within 5.
4. Write `Look: <id> - why` at the top of `plan.md` and append the id to the channel's video log. Tell the owner which look and why; he can override.
5. Inside a look, vary the film: accent colour (one per film), the key face from that look's allowed fonts, hero treatment (cut-out / duotone / silhouette only where the look allows it), light direction, and which signature device you use (pendulum, ribbon, bubbles, chips...). Two films in the same look must still be told with different heroes and different devices.
6. One look per film (never mix). You may borrow ONE small device from another look only if it is named in `plan.md`.
7. The owner's explicit choice of a look beats this rule (log it).

## Topic -> candidate looks (starting point, not a rule)
| topic | candidates |
|---|---|
| invention / history story (objects) | editorial-cream, paper-line, ink-one-take, peach-window, grey-gobo |
| war, conflict, rivalry, "he said no" | colour-fields, mono-noir, silhouette-noir |
| tech / AI / numbers | lime-cut, studio-white, paper-line |
| mindset / discipline / money psychology | mono-noir, silhouette-noir, peach-window |
| hot take, list, social hook | hype-mint-black, colour-fields, lime-cut |
| transformation, before / after, editing service | lilac-before-after, raw-vs-edit |
| product / brand breakdown | grey-gobo, studio-white |

## How a look is built (any model)
1. `kit/build_look.sh <project dir> <look id> <cards>`: needs `words.js` in the project's `build/` (see `kit/proof_words.js` for the format: `var W = [["word", start_s, end_s], ...]; var S = [card start frames]; var NSC; var TOTAL;`), the cut-outs in `<project>/assets/`, EffectCraft GUI open with `--control 9877`.
2. Edit the copied `look.jsx`: `SET` (setup lines), `KEYW` (key words), `files` (cut-outs) and any look-specific devices; keep numbers from SPEC.md.
3. Render stills with `render_frame` (contact sheet) at 0.15 / 0.4 / 0.8 / 1.2 / 1.8 / 2.6 s and one mid-frame per card; fix; open the project for the owner; never export.
