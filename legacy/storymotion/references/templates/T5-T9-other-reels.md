# T5–T9: the other five reference reels (read from frame sheets, 2.5–4 fps)

Honest scope: T1–T4 have a proof recreation each (PROOFS.md). T5–T9 are **specs from frame sheets only**; the kit
covers most of them, the gaps are listed per template. Heroes in every reference are AI-made (asset sheet = same idea).

## T5 · "Prop parade" (DbYV): mint/white + black with red glow, HARD cuts, one prop per beat
- Cards: mint/white paper cards alternate with black cards lit by a red bloom. Hard cuts (`enter/exit='none'`), one `Hit` per cut.
- Heroes are quirky props that **are** the idea: red-book-head man, yellow TV, phone, "?" marks, statue, banknotes in a
  dashed orbit (`Ring dash`), eyeball with neon tick marks, thumbs-up on a red disc with caution `Tape`, crowned smiley head
  on clocks, man walking a red runway.
- Type: glitch/blur-in title word (blur 12→0 over 8 f, 1-frame RGB offset), small setup line above.
- Recipe: kit `Shot` hard-cut + `Cut` (`from` slide-in, `spin`), `Disc`/`Ring`/`Tape`. **Gap:** glitch title (add RGB-split
  span in the template, 8 f); runway = `Tracks`.

## T6 · "Biography world-hop" (DaFp, Nvidia story): every card is its own world, colour-flip emphasis
- Worlds in order: pale grey + green flash → grey photo-stool landscape + red "HE SAID NO" → red noir with ghost word
  "OFFER" and a hand holding cash → red + portrait cut-out rising (real person; AI disclosure) → torn-paper wood with
  portrait in the tear + "15 years later" → blue sky + building + bird → black UI screen + spiral/green funnel with
  people icons → yellow sun-burst disc "conviction".
- Emphasis = **colour flip of the whole card** (a 2-frame negative/cyan flash on the portrait, then red), a scale-up of the
  key word, a bird/hand entering from the frame edge. Stack-of-ghost-words background ("NOBODY SAYS" ×5, 10 % opacity) for the CTA line.
- Recipe: per card `Ground look` change (look per card is allowed ONLY in this template), `Cut` hero cropped by the edge,
  `Ring`/`Spot`. **Gaps:** torn-paper mask (use a PNG from the asset sheet B), screen-UI card (build in code).

## T7 · "Silhouette → noir list" (Da6i, Portuguese, editor credit)
- Card 1: white paper, huge **black silhouette** (thinker, hand on chin) cropped bottom-left with a soft shadow bloom;
  small italic serif setup ("Se você ainda está") + bold red grotesque key ("confuso") that doubles/echoes and blurs out;
  a red line curves across the brain (SVG path draw, 30 f).
- Card 2: black + dark-red light; serif italic "você tem" + red bold "3 moedas"; **three icons drop in one by one**
  (clock, cash stack, brain), then a thin white curve connects them (path draw), then they shuffle order (swap = 14 f ease).
- End: name in serif italic + red sans job title ("Editor de Vídeo") = signature card.
- Recipe: `Cut` with `tint` (silhouette = brightness(0)), `Hi`, SVG path draw (`strokeDashoffset`), `Ring`. **Gap:** none big.

## T8 · "Raw vs My Edit" (DXpQ): showcase mode, already in motion-graphics-master `creator-raw-motion-edit.md`
- Frame = grey desk; left a small "Raw" mic tile, top "My Edit" red label, the 9:16 card sits inside a rounded white frame
  with shadow, handle `@name` under it in a script face. Inside: yellow / white cards, black-and-white halftone hands
  (finger point, megaphone, book), running man on a clock, hanging figure, TV-head on yellow disc, grow bars (black vs yellow).
- Words are heavy grotesque with tiny italic aside ("no" above "plan"). Cards 0.8–1.6 s, hard cuts, bar chart grows last.
- Use the master's raw-vs-edit mode for the frame; this spec only lists the card grammar.

## T9 · "Navy statue explainer in a phone frame" (DcVR): T1 recoloured
- Cream paper + faint window panes + leaf shadow, navy accent, phone-shaped frame, tool-icon chip top-left, comment CTA
  ("Comment 'Motion' to get XML and assets") fixed at the top of EVERY card (script "Comment" + sans keyword).
- Beats: hourglass on a navy disc (tilts in) → statue head with open brain + hanging bulb → brain on disc "BRAIN … will
  remember" → thinker silhouette → timeline bricks with a playhead (clip blocks slide in, playhead line sweeps) →
  **icon orbit**: an arc (thin circle) with chips (scissors "Cuts", note "Musics", mixer "Sounds", hourglass "Timing") that
  ride along the arc one by one → hourglass again, large and faint, behind "MEMORABLE once" → bricks + "EDITING" key.
- Recipe: `LOOKS.navy`, `Cut` on `Disc`, `Arc` + chips (`Arc` in sm.tsx), blocks = `Tape`-like rectangles with stagger;
  the CTA header = `tag(y)` in the template at the top. Proven already by `rm/2026-12-storymotion-ai-insaan`.

## Common to all nine (what to copy)
1. **One idea per card, one hero**, hero is a symbol, often cropped by the frame edge.
2. **A world per film** (T6 is the exception: a world per card).
3. **Setup line small + key word huge**; accent = one colour (+ black/white).
4. **Never still**: hero idle drift, gobo spin, ring spin, orbit, cursor blink.
5. **Hard cuts need a hit; calm dissolves need none.** Voice 2.6–3.2 w/s.
