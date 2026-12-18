# V11 design pass — the UI-reel design language (master plan)

**Owner, 2026-12-18:** the M7 promo "runs in one world" but is still not the reference result. Study the reference
reels, rebuild one or two films in their language to learn it, and update the skill. Stay on V11. Work on design only.
Use real design judgement (glassmorphism and similar styles). Clicks get a unique cursor. No whoosh or push SFX.
Use the reference reels' premium SFX.

## What the 12 reference reels actually do (measured inside the 9:16 video panel; numbers only, no reel names)
- **Length and format:** 15 s, 9:16. One app story per reel: a headline, the app doing one thing, and the app icon at the end.
- **Ground:** never a flat colour and never a dark mat. It is one of three kinds:
  - a wallpaper photo (landscape);
  - a soft defocused wallpaper of big glossy shapes in the brand hue (glass pills, curved glass sheets);
  - near-white with soft grey glass waves.
  The depth comes from that defocused ground behind crisp UI, not from 3D desks.
- **UI:** real-fidelity app parts (window chrome, menus, notifications, composer, chips, cards). White, radius ≈ 3 % of
  the panel width, soft wide shadows. Frosted glass where it sits over the wallpaper.
- **Type:**
  - One headline per reel, set big. A line spans about 75 % of the width, left aligned near x = 6 %. It is typed with a
    caret at about 12–18 chars/s.
  - One word may be marked with a highlighter (a yellow block behind the word).
  - It leaves with a blur-out or a push-through.
- **Camera:** the frame pushes into the UI element that matters (menu, button, card), then pulls back to show the
  context. M2 measured: rhythm still ≤ 35 %, hold ≤ 0.7 s, median fill 0.77–0.96. M7 measured: camera 42–78 %,
  parallax 69–94 %.
- **Continuity:** one element carries the story across cuts:
  - a notification shrinks and becomes the message card;
  - a photo leaves its window and lands in a document;
  - a lens circle magnifies into the next scene.
  Cold cuts are rare.
- **Cursor:** a small arrow on a curved, eased path (about 0.4–0.6 s per move). On click, the target answers within
  2–3 frames: a menu opens, a row turns blue, the button depresses.
- **Ending:** the app icon (a squircle) alone, large and centred, with a soft shadow. It settles about 1 s before the end.
- **SFX (from the audio):** music carries the beat. The UI events add short, bright transients, mostly 2–6 kHz: key
  clicks while typing, a tick or pop as cards land, a click on each cursor press, a soft chime on notifications. No
  long whooshes.

## Decisions
1. **Reference SFX are not shipped.**
   - They are baked into the reels' mixes with music. A clean cut needs a separation model, and the rights belong to
     whoever made the reels.
   - Instead we ship sounds of the same kind and band: Kenney *Interface Sounds* (CC0, 100 UI sounds, in
     `assets/sfx/ui/`), mapped per event.
   - The reference audio stays private and is used only to measure event density and band.
2. **No whoosh by default.** Camera moves are silent. Sound marks events (type, click, land, notify, hero), never
   movement. The rule goes in `sound-studio.md`, and film_lint flags `whoosh` / `swoosh` files.
3. **Design is invented per film, never limited to a list** (owner, 2026-12-18: "koi limit set mt krna"). The only
   limit is flat. `references/design-styles.md` holds the anti-flat bar plus measured starting points:
   - glass over wallpaper;
   - clean light UI;
   - photo-ground editorial;
   - dark product;
   - flat print.
   Each lists when it fits, its ground, its materials and its tells. The plan describes its own look (`- Style:`).
   `taste.md`'s glassmorphism warning becomes conditional: glass is right over a real wallpaper and wrong as cards on
   a void.
4. **A unique cursor.** The kit `Cursor` gains a brand variant:
   - a rounded arrow with an accent rim and a soft shadow;
   - press = squash to 0.88, plus a ring ripple in the accent colour;
   - `cursorPath()` gives curved, eased moves between targets.

## Kit work (assets/kit)
- `ui.tsx`:
  - `Cursor` `variant: 'mac' | 'brand'`, `accent`;
  - `cursorAt(f, keys)` curved path plus press;
  - `Highlight` (marker behind a word);
  - `ContextMenu`.
- `bg.tsx`: `Wallpaper` kinds `glass-pills` | `glass-waves` | `photo` (defocus + scale drift) | `white-glass`.
- `continuity.tsx`: `LensReveal` (a circle that magnifies into the next scene).
- `kinetic.tsx`: `TypeOn` gains the `highlight` word and a blur-out exit.
- Each part gets its selfcheck line.

## Study films (9:16, 15 s, 60 fps)
- **A. "Tally"**, the round-1 brief, rebuilt in the reference language. It compares directly to the two flat films.
- **B. "Motion Graphics Master"** as a UI reel: a typed prompt → the plan → the render → the finished frame → the icon.
- Gates on both: rhythm, fill, depth, smooth, mix, a11y. Then the owner watches.

## Skill updates (V11, no new version)
`design-styles.md`, `sound-studio.md` rule, `taste.md` conditional glass, SKILL.md step 3 names a Style (≤ +2 lines),
`assets/sfx/ui` + THIRD_PARTY entry, CHANGELOG under v11.0.0 follow-up.
