# Continuity — one object becomes the next (V11 M1)

Read at step 3 (storyboard) for any one-take film: UI/product promos, app stories, short explainers. Measured on 12
professional 15 s UI reels (docs/V11_MASTER_PLAN.md §3): 0 cold cuts, ~10 % still frames, longest hold ~0.3 s, 60 fps.

## The handoff rule
Every shot's hero is **born from an object of the previous shot**. Write it in the plan as `- Handoff: <object> → <object>`; in `Mode: ui-promo` plan_check requires it on every shot after
the first and prints the chain.
A cut is allowed only at the peak speed of an accelerating move (`M.crashOut` into it); never from a calm frame.

## When the story says X → use Y
| The voice / brief says | Picture | Primitive |
|---|---|---|
| a product/app is introduced | its icon centre, features orbit it and get pulled in | `Orbit` (`collapseAt`) → `Ripple` press |
| "you type / ask / search" | icon becomes the input, the line types itself at display size | `SharedElement` → `TypeOn` |
| the answer / result arrives | the card shrinks into the sent message; the reply lands under it | `SharedElement` state → small entrance |
| focus on one detail | camera pushes to that element (it fills ~95 % of width), then pulls back to context | `focusKey` keys in `<Camera ease={M.cruise}>` |
| stages of one thing | one container morphs state by state (button → menu → card → pill) | `SharedElement` (3–5 states) |
| a press, a confirm, a ping | rings from the pressed object | `Ripple` |

## Primitives (assets/kit)
```tsx
// continuity.tsx
<SharedElement dur={26} states={[
  { at: 0,   box: { x, y, w: u*.17, h: u*.17, r: u*.045, bg: accent }, shadow: .8, content: <Icon/> },
  { at: 108, box: { x, y, w: u*.83, h: u*.11, r: u*.03,  bg: '#fff' }, content: <ComposerRow/> },
  { at: 136, box: { x, y, w: u*.89, h: u*.5,  r: u*.045, bg: '#fff' }, content: <TypeOn …/> },
]}/>                                            // box x/y = CENTRE; content is laid out at its own size and scales with the box
<Camera keys={[[0,cx,cy,.94], [136,cx,cy,1], focusKey(272, cardBox, W, 1.06), [360,cx,cy,.95]]} ease={M.cruise} blur={false}>
<Orbit items={chips} cx={cx} cy={cy} r={u*.33} collapseAt={52} collapseDur={26}/>   // motion blur only during the collapse
<Ripple x={cx} y={cy} at={80} size={u*.17} color={accent}/>
// kinetic.tsx
<TypeOn text="Ready to ship?" emphasis="ship?" at={142} cps={22} lines={2} family={FAMILY} maxWidth={u*.79} max={u*.15} caretColor={accent}/>
```
- `TypeOn` counts grapheme clusters (Urdu diacritics stay on their letter) and accepts `dir="rtl"`; its size is fitted
  to the full text once, so it never re-sizes while typing. Reference typing speed is ~22–24 graphemes/s.
- Camera keys with `EASE.move` stop at every key; for a continuous one-take use `ease={M.cruise}` and let the keys
  carry the speed changes.
- Working example: `tests/remotion-worlds-smoke/src/ContinuitySmoke.tsx` (9:16 and 16:9).

## Real-fidelity UI (assets/kit/ui.tsx)
Grey bars and lorem read as "AI-made". Build the screen from real parts with real words; every part fills its parent
box, so it drops straight into a `SharedElement` state or a positioned div.
`AppIcon` · `Window` (traffic lights, title, sidebar, light/dark) · `Composer` · `MessageBubble` (avatar initial, `mine`,
`dir`) · `Notification` (glass) · `SearchBar` (`query` can be a `<TypeOn/>`) · `Dock` · `Cursor` (`press` 0..1, pair with `Ripple`).
Working example: `tests/remotion-worlds-smoke/src/UiKitSmoke.tsx` (window born from its dock icon, notification born from the composer).

## Material timing (`MAT`, `matDur` in mg.tsx)
`matDur(px, 'glass', fps)` = the distance-based duration × the material's weight; ease with `MAT[m].ease`.
| material | × duration | ease | use for |
|---|---|---|---|
| `heavy` | 1.35 | softLand | devices, big cards, hero objects |
| `metal` | 1.3 | snapSettle | hardware, coins, locks |
| `glass` | 1.1 | glide | panels, notifications, overlays |
| `type` | 1 | softLand | headlines, labels |
| `paper` | 0.9 | softLand | messages, sheets, list rows |
| `liquid` | 1.2 | softInOut | blobs, fills, progress |
| `chip` | 0.7 | snapSettle (+overshoot) | small chips, badges, the cursor |
Only `chip` may overshoot. Heavy things never bounce.

## Rhythm gate
`python S/scripts/rhythm_check.py out/preview.mp4 --profile ui-promo` — still ≤ 35 %, longest hold ≤ 0.7 s,
cold cuts ≤ 1 per 15 s, ≥ 50 fps. It measures rhythm only; it never approves design. Map where the frame goes still:
holds usually hide in typing (letters change a few pixels) and in eased camera keys.
`python S/scripts/fill_check.py out/preview.mp4 --profile ui-promo`: the focal content's median fill must be ≥ 0.6 of the
frame, with ≤ 20 % of frames below 0.5. It prints the times of the small frames; push the camera in (`focusKey`) or let
the object grow. In 16:9, size UI parts from the frame width, not from the short side.

## Never
- Fade-up entrances for an object that could be born from the previous one.
- Text that reflows inside a morphing box (lay it out at its own state size; `SharedElement` does this).
- Motion blur on slow moves; spring bounce on heavy objects; a cold cut out of a hold.
