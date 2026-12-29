# plan.md format (plan_check.py reads exactly this)

```markdown
# Plan: <title>

## World
- World: ONE place every scene lives in (a desk seen from above, a city at night, one long UI canvas, a museum wall…)
- Hero: <1–3 word name> — ONE object that travels through the whole video and carries the meaning (name it in most blocks)
- Look: background colours (dark ↔ light rhythm), ONE accent (only on the hero/keyword), materials
- Type: fonts that exist in the project (kit: Inter 700/400, JetBrains Mono); numbers in mono
- Sound: 1 line (texture of SFX, music yes/no)
- Brief: (V3) 2–3 sentences a director would say: the feeling, the energy curve (e.g. calm → build → peak → rest),
  the look with real hues (start from a `LOOKS` preset, change hues; `references/taste.md`), one thing the film must NOT look like

### S1 · "<sentence 1 exactly as in script.txt>"
- Gets: after this line the viewer knows ___
- Device: <id from references/visual-devices.md or a move id from moves.md> (+ <id> for a sub-beat)
- Picture: concrete frame description; sub-beats with their spoken word ("on 'ten percent' the slice lifts out")
- Focal: the one object + its size (e.g. pie 65 % width)
- Motion: what moves, how many frames, which easing; the hold
- Depth: <background layer> / <object + its material + shadow> / <foreground: words, labels>
- Words: ≤ 5 per beat, beats split by →, keyword in **bold** (or `none`)
- In: start | morph | travel | match | bg-flip | zoom | fold | cut — plus how
- Out: how the last frame becomes the next scene
- SFX: event → sound (or none)
- Tests: mute ✓ · how ✓ · focal ✓ · chained ✓ · depth ✓
```

Syntax: several devices joined by ` + `, depth layers by ` / `, word beats by ` → `. Quotes inside the sentence are fine.
**Every field is required** in every block (plan_check fails on a missing one), `SFX` too: write `none` if a
sentence has no sound yet. `In` must be one of the listed words. Save plan.md as **UTF-8** (Windows Python: `open(p, 'w', encoding='utf-8')`).
**Honest tests**: a test you'd score below ~80 % is `?`, not ✓. `?` fails the check, so redesign that block (better device, fewer things).
Long line = 2–4 sub-beats in ONE block, one focal object per sub-beat; more than 4 means the picture is crowded.
Size while planning: focal 50–80 % of the width (9:16 usable 960 px; wide rows wrap or stack); words in that beat's free zone inside y 240–1600.

Rules plan_check enforces: one block per script line in order, every field filled, known device ids (or `custom: …`),
≤ 5 words per beat, S1 `In: start`, ≤ 2 `cut`, the hero's short name in ≥ half the blocks, no `?` in Tests, no device or transition 3× in a row, ≥ 4 different devices
(or half the sentences), Depth ≥ 3 layers, all 5 tests ✓. It can't judge taste: that's your step-4 self-score and the critic.

## V2: beat-led shots (default for new plans; V1 one-block-per-line plans still pass)

Plan the story before the shots: read the whole script, mark the hook, the turns and the payoff, then cut it into
**shots by meaning, not by punctuation**. Headings name the script lines each shot covers; the World header gets
`Mode`, `Arc` and `Profile`:

```markdown
## World
- World: … (as above)
- Hero: <name> — <how it travels>      (or `- Hero: none — talking head` / `none — B-roll led`)
- Look: … · - Type: … · - Sound: …     (one line each, as above)
- Mode: documentary                     (legacy/guides/modes.md)
- Arc: curious → uneasy → surprised → sure
- Profile: none                         (or the STYLE_PROFILE.md path)
- Idea: <the chosen idea in one line> — rejected: <another idea>; <a third, of a different KIND>
- Hero moment: B7 — <the one screenshot-worthy frame that gets the hardest work: 3D, a shader, a dense build>
- System: smooth · shutter · accent = <one meaning: "the light", "done", "on">
- Treatment: object + data             (V11: what the film is made of)
```

**V4 header lines** (plan_check enforces them on V2 plans):
- `Idea`: write the first idea, then two more of a different KIND before choosing (one world documentary, a held
  single object, a typographic essay, a real-evidence montage, a joke with a character, a UI documentary of one task;
  a "X becomes Y becomes Z" chain is the most over-used). Cover-the-topic test: swap the subject for a competitor's or
  another story's; if the film still works, it is the category's film, not this one.
- `Hero moment`: the one frame worth a screenshot. Build it first (step 6) and look at it before the rest.
- `System`: clock (`smooth` or `twos`), ONE blur grammar (`shutter` / `smear` / `crisp`), the accent's one meaning (premium.md).

**V11 lines** (plan_check enforces them on V2 plans):
- `- Treatment: ui + typography` (header) is what the film is MADE of. Choose it before the devices: typography ·
  object · ui · data · environment · character · abstract · footage (a lead plus at most one second). A product promo is
  `ui`, a money story is `data + object`, a manifesto is `typography`. If the treatment is wrong, no device saves the film.
- `- Attention: the typed question → the bold word → the send press` (every Weight-3 shot) says where the eye goes in
  the first look, the second look and the payoff. Size, contrast and motion follow that order. Two things that both
  shout means there is no first look.
- `- Handoff: icon → composer` (any shot; required after the first shot in `Mode: ui-promo`) names the object in the
  previous shot that this shot's hero is born from (`legacy/guides/continuity.md`). The left side must be named in the
  previous shot. On PASS, plan_check prints the chain (`Continuity: icon → composer → card → bubble`), which is the
  film's spine at a glance. In ui-promo a cut is only `In: cut — masked: <the fast move it hides in>`.
- `- Variants: a the card shrinks into the bubble; b the bubble swallows the card` (optional, Weight-3 shots only, 2–3
  ideas; V11 M5). Build each behind `variant('B3', 'a')` (mg.tsx). `python S/scripts/best_of.py --shot B3 --frame <f>`
  renders them side by side. The critic picks from that sheet, not the builder: `- Pick: b — reads in one look`. The
  picked label becomes the `variant()` fallback, and the losing branches are deleted before delivery.

**V12 visual writing** (plan_check; WARN lines never fail a plan, the rest do):
- `- Concepts: literal: the card is stamped done; demonstration: the cursor presses send by itself; metaphor: a baton
  handed over` + `- Chosen: demonstration — the act itself, no symbol` on every Weight-3 shot. Three ideas of three
  different kinds (literal · demonstration · metaphor · data · typography · character · environment · contrast ·
  evidence · process · scale · abstract) before the first one wins. Missing = WARN; malformed = FAIL.
- Stock AI imagery is not a picture: glowing brain, robot head, hologram, floating card, circuit board, binary rain,
  lightbulb, gears, rocket, handshake, AI sparkle, neural web. On a Weight-3 shot it FAILS, elsewhere it WARNS, unless
  the line itself says the word (a film about rockets may show a rocket).
- A line that says something is DONE (use, control, click, type, open, send, book, fill, run…) shows it happening: the
  cursor moving, the field filling, the window changing. "AI uses your computer" is a desktop where the pointer moves on
  its own and a task completes, never a robot next to a laptop. Otherwise WARN, unless a `demonstration` concept is chosen.

**Weight per shot** (`- Weight: 1|2|3`, required on V2 shots): 1 = connective (fast, small, a cut or a word swap),
2 = supporting, 3 = the point (slower, larger, held to reading time + 0.5–1 s, its own sound). At least one 3 and at
most a quarter of the shots. Animating every shot the same is the number-one AI tell.

```markdown
### B1 · L1 · "One man sold ten percent of Apple"
- Weight: 2
- Gets: …   (the 11 fields as above)
### B2 · L1 · "for just eight hundred dollars!"
- Weight: 3
### B3 · L2-3 · "<all of line 2> <all of line 3>"
- Weight: 1
```
Each shot has the same 11 fields as above, plus `Weight`. `L3` = a part of line 3 (the quote must be inside line 3); `L2-3` = all
of lines 2 and 3 in one shot. Shots go in script order; every line needs at least one shot.

**When to split a line**: it has two pictures (two numbers, a before and an after, a "but"), or it runs longer than
~4 s and its second half needs a different focal object. **When to merge lines**: they describe the same picture
(a list, a build-up, a quote and its speaker) and a new shot would only re-show it. **When to hold**: a real photo,
face, quote or payoff the viewer must read: `Motion: hold — 40 f` and no new device.
Extra rules for shots: `Gets:` says what changes in the viewer's head (a shot that changes nothing is cut or
merged); `Device: footage` (or another footage device) for real B-roll/archive/talking head, with the file in
`Picture:` and in media.json; change shot size between neighbours (wide → close → detail) unless a hold is the
point; mood changes only at the `Arc` turns, written in `In:` ("bg-flip — the problem starts").

## Word cues: what is said is what is seen (V5)
Start from the word map: `python S/scripts/sync_check.py words words.json` lists every content word with its time.
In each shot write the change on its word as `on 'word' → what changes` (multi-word: `on "eight hundred" → …`;
the first word is the timing key, used in code as `wf('eight')`). Every **number**, **name** (a multi-word name
counts once) and **bold** word of the shot's text needs a cue or must appear in `Words`. `Motion: hold …` shots need
none. Gates: `sync_check.py plan` (step 3), `sync_check.py code` (step 6: each cue timed with `wf()`), `sync_check.py
render` (step 8: the picture really changes within −3…+6 f of each cue, ≥ 80 % of cues).

## Film structure (measured, 119 professional brand films; openmotion catalog, `THIRD_PARTY.md`)
Group shots into **sections** (one idea each, shown in the plan as `### Section: <name>`; optional). Medians, not
targets: a film of ~44 s (26–66) has ~10 sections of **~4 s (3–6)**, a new section every ~4 s. The opening section
is ≤ 4 s and states the claim, and **frame 0 is the poster** feeds show before play: the subject is already in
it, moving (never a blank, black or lone small mark the film builds from; `motion_check` warns); the last is ~3 s and is a lockup (brand, CTA or the
hook's answer: 51 of 119 end on the brand). No single section takes more than ~20 % of the film. Product films
repeat one beat three times with rising stakes (task → result, task 2 → result, task 3 → results wall), then sum up.

**Slide test** (each section): one thing on a ground with a caption under it is a slide, however well it eases. Give that stretch one of: full bleed (the material is the frame) · macro (cut to the detail that changed, large) · in space (a row or wall in perspective, the camera stepping along it) · all at once (every version flies out into a wall, one pulled forward) · collision (two things meet, one comes out). Never the same way out twice in a row. Captions and tags keep ONE screen position for the whole film while the world changes behind them, and never sit over the thing they describe.

## The user's own visual notes (input 3)
When the user gives a visual prompt per sentence (or a shot list), each note becomes ONE shot with `- Source: user`
and the note copied word for word into `Picture`. plan_check then only needs `Picture` and `Words` in that block and
never asks you to redesign it (no device id, depth or tests required). Fill the other fields only where the note is
silent, and keep any wording the user gave (colours, objects, on-screen text). Shots the user left open are designed
normally and pass every check.

## Worked example (real, built 2026-12-08: "He sold 10% of Apple for $800", 9 sentences)

```markdown
## World
- World: a flat top-down paper "ledger table"; every object is paper lying on it; the camera only travels and zooms
- Hero: slice — the amber 10% slice: cut from the pie → in the contract → sold into the receipt → speck beside a giant ring
- Look: deep green #0F3D30 ↔ cream #F2EBDD; ONE accent amber #FFB21A (slice, its numbers, CTA keyword); debt red only on stamps
- Type: Inter 700 for spoken words; JetBrains Mono for every number, date, the receipt
- Sound: paper slides, one stamp, typed ticks, a low swell on the reveal; no music

### S1 · "One man sold ten percent of Apple for just eight hundred dollars!"
- Gets: someone sold 10% of Apple for $800
- Device: object-twist + price-tag
- Picture: cream donut pie with the Apple logo in the hole; on "ten percent" the amber 10% wedge lifts out; on "eight hundred dollars" a paper tag "$800" swings onto it
- Focal: pie 65 % width, then the lifted slice
- Motion: pie rotates in 22 f (enter, from blur); slice pulls out 14 f (move); tag pop 12 f + damped swing; hold
- Depth: green field with drifting light / paper pie with drop shadow / words "**10%** of Apple → just **$800**"
- Words: **10%** of Apple → just **$800**
- In: start — frame 0 already moving
- Out: the slice slides back into the pie as the camera settles
- SFX: paper slide on the pull; tick when the tag lands
- Tests: mute ✓ · how ✓ · focal ✓ · chained ✓ · depth ✓

### S5 · "But he feared the company's debts, so just twelve days later he sold his share for eight hundred dollars."
- Gets: fear of debt → only 12 days later → sold for $800
- Device: bg-flip + stamp-hit + calendar-tick + receipt
- Picture: on "But" the table turns dark; on "debts" three DEBT stamps hit the contract and it shrinks; on "twelve" a calendar ticks APR 1 → APR 12; on "share" the slice tears out of the contract; on "eight hundred" a receipt prints "10% APPLE … $800" and the slice drops into it
- Focal: contract (70 % width) → calendar (50 %) → receipt (80 %, camera zooms 1.45)
- Motion: stamps pop 10 f, 5 f apart; ticker linear 14 f; contract exits down 12 f; receipt prints 16 f; slice travel 14 f with speed blur
- Depth: dark field / paper contract, calendar, receipt with shadows / words "feared the **debts**"
- Words: feared the **debts**
- In: bg-flip — light paper table turns dark on "But"
- Out: the receipt stays and grows a new line (S6)
- SFX: one stamp on the first DEBT; a page flap on the calendar
- Tests: mute ✓ · how ✓ · focal ✓ · chained ✓ · depth ✓

### S7 · "Today Apple is worth trillions, and that ten percent would be worth billions."
- Gets: Apple is worth trillions now; that 10% would be billions
- Device: scale-compare + ring-fill
- Picture: camera pulls back hard: the receipt becomes a speck bottom-left; a giant ring with the Apple logo and "$ TRILLIONS" fills the frame; on "ten percent" a 10% arc lights amber; "10% = **billions**" beside the tiny "$2,300"
- Focal: the ring (85 % width) against the speck
- Motion: camera zoom 1.45 → 0.3 over 26 f with blur; ring draws 30 f; arc 14 f; hold
- Depth: light field / ring + paper receipt with shadow / words
- Words: **trillions** → 10% = **billions**
- In: travel — the pull-back from the receipt is the transition
- Out: ring fades; camera returns to the receipt, which folds into the quote card
- SFX: low swell under the pull-back
- Tests: mute ✓ · how ✓ · focal ✓ · chained ✓ · depth ✓
```

Lessons from that build (fold them into new plans):
- The critic's main hit was **scale**: paper objects at 40 % width felt empty in 9:16. Zoom the camera so the focal object fills 50–80 %.
- Words placed under an object collide when the object grows: put words in the free zone of THAT beat, not one fixed spot.
- Short lines in non-English TTS get spread (estimated) word times: key quick beats on the first reliable word plus fixed offsets.
