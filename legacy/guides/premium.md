# Premium, not flat: the numbers

"Premium" can't be checked; these can. Sources: 4,288 moves measured frame by frame in 53 professional films
(motionmaxxing study, Apache-2.0; `THIRD_PARTY.md`), 6 studied pro reels, an earshot study of 39 motion videos, and
our own built videos. Numbers are medians: starting values, not targets. A better reason for THIS film beats them;
say it in one line in the plan.

## What makes pro films premium (common grammar)
1. **Few cuts, continuous transformation**: things morph, the camera travels, the effect of one beat becomes the next.
2. **One focal element at a time**, big, inside a built world (ground + light + depth), never a card on a void.
3. **Words are spoken, not written**: 1–5 words on the voice, one keyword restyled.
4. **The object IS the meaning**; the claim is performed, not captioned (proof first, then the words).
5. **Real UI, real photos, real logos**. No fake dashboards, no invented numbers.
6. **Emphasis is spent, not spread**: ≤ 25 % of shots are Weight 3; big needs small around it; endings get smaller.
7. **Time breathes**: a designed breath (0.6–1.5 s, one living thing) before what matters; stop before the idea is spent.

## Anti-flat contract (every frame)
| Layer | Minimum |
|---|---|
| Background | near-white with one or two large soft glows of one hue, drifting slowly; or a real photo out of focus. Never a flat swatch |
| Objects | white sheets with a thin edge, glass, real photos. Soft **Shadow** in the film's hue under anything that floats |
| Light | one light logic for the whole video; **LightSweep** on the hero moment (max 2×) |
| Camera | **Camera** keys; **Parallax** layers at 2–2.4× speed ratios; on holds keep ≥ 1 px/f drift (the template's ambient drift does this) |
| Scale | focal object 50–80 % width; 1 hero + ≤ 2 supporting things; ink + objects cover 5–44 % of the frame |

## Durations (measured, 30 fps; scale by fps/30)
All moves pooled: median **10 f**. 13 % are 2–3 f snaps, 12 % run over 1 s.

| Thing | Frames | Ease (kit `M.*`) |
|---|---|---|
| Card / panel / word landing | 12 (p25–75: 6–21) | `M.softLand` |
| Hero object, logo, CTA element landing | 11 (18–30 for a logo from 3.5×) | `M.snapSettle` |
| Medium move, camera push | 10 | `M.glide` |
| Opacity (a helper, never alone) | 4–6 | `M.cruise` |
| Blur in / out | 7 (12→0 px in a focus reveal) | `M.softInOut` in, `M.gentleIn` out |
| Exit across the frame / into a cut | 13 / 17, ends at peak speed | `M.accelExit` / `M.crashOut` |
| Whip | 7–8, cut at peak speed | `M.whip` in, `M.accelExit` out |
| CTA / sign-off supporting moves | **6** (the most staccato part of a film) | `M.snapSettle`, `M.softLand` |
| Drift, creep, counter | 26+ | `M.cruise` |
| Stagger of siblings (letters, tiles, rows) | 1–3 f apart, uneven (3,2,2,2…), each move ~2× the gap so tails overlap | — |
| Whole words in a phrase | 2–4 f (hook) · 4–6 (headline) · 8–12 (voice-led); land 0–2 f before heard | `M.softLand` |
| Reading hold | floor 0.45 s after the line completes (voice carrying it); 0.2 s per word for 2–5 words | — |
| Designed breath before a payoff | 0.6–1.5 s, one living thing on it | — |
| End hold (resolved, something alive) | 0.6–1.4 s; the CTA beat ≤ 25 % of the film | — |

Distance sets the length, not habit: `durFor(px, weight)` (kit) gives ~11 f for 100 px, ~16 f for 400 px, ~23 f across 1080 px; heavy things x1.35, light x0.7. Exits run ~0.65x their entrance.

## Easing rules (measured; a `spec.md` may choose otherwise)
- **Land decelerates, leave accelerates.** 58 % of landings ease out; 37 % of leavings ease in (scale exits 42 %, blur-outs 63 %). Don't ease-out exits by default.
- **Entries spend two decaying channels** (offset, scale or blur); opacity is only a 4–6 f helper. 16 % of entries are a 1-frame hard cut: use that for UI rows and state changes.
- **Overshoot is rare, late and small**: < 9 % of moves, peaking late (t ≈ 0.7, `M.popOver`); ~1 in 8 moves in hooks, 1 in 18 in proofs. **No bounce by default**; one visible spring (`M.bounceHard`) only if the film is playful.
- **Arrival decelerates from oversize**: logos 1.4–3.75×, cursors 1.5–5×, a thesis word from ~0.39 H, cards from 1.4–3.3× camera scale. Nothing identity-bearing grows from 0. Spend scale once; the ending gets smaller. Growth from small is fine only when the growth IS the content (a dot becoming the next scene, a 1-frame tile cascade).
- Linear only for drift, fades, counters, progress, tickers.
- **Travel bends**: give x and y different eases (x `M.glide`, y `M.softLand`) so a thrown thing arcs instead of sliding on a ruler.
- Old names still work: `EASE.enter` ≈ landing, `EASE.exit` ≈ leaving, `EASE.move` = in-out travel, `EASE.pop` = overshoot (rare now).

## Camera (measured)
| Move | Do |
|---|---|
| Reveal / reframe | `snapZoom`: a one-frame jump closing 25–45 % of the gap, then a 9–18 f `softLand` tail. Never one long global ease-out zoom |
| Push / pull size | by duration (`pushFor`): 6 f punch 1.25×, 12–18 f 1.4×, 20–45 f 1.5×, slow drift 2.4×; a reveal pull 1.8× with ease-in |
| Pan across a scene | two pushes with different accelerations (fast first, a slow drift, an accelerating second), never one ease |
| Dive into a detail | `dive`: log-scale at a constant octave rate, toward a feature of the object (not its centre) so it exits the frame edge |
| Hold | the camera never parks: ≥ 1 px/f or 0.5–1 % scale creep; if the camera must be still, move something else |
| End of a shot | end still moving (accelerating exit, still-shrinking lockup); the next shot inherits the speed |
| Operator feel | lead the subject: key the camera ~3 f ahead of where it lands; a small settle on landings; a slow two-sine float only while travelling, zero on holds |
| Reframing on every beat | reads as a metronome swinging left-right; move the camera only when the beat gives it a reason (a new place, a scale change, following the hero) |
| One camera group | the whole world moves as ONE transform; cursors and screen-fixed captions sit outside it; text is never zoomed alone |

## One film system (decide once, write it in the plan's `System:` line)
- **Clock**: `smooth` (default) or `twos` (`twos(f)`: every pose holds 2 f, onsets on even frames) for a drawn, hand-posed feel. Never mix in one shot.
- **Blur grammar, ONE of**: `shutter` (the kit Camera's speed blur or Remotion `<CameraMotionBlur>`: everything blurs by its own speed; author no extra smear), `smear` (`Smear` on the first 2–4 f of fast moves only, halving per frame; consumer/premium), `crisp` (hard steps, no blur; technical/indie; change content during whips instead). Mixed grammars read as different authors.
- **Accent**: one colour with one meaning ("on", "done", "the light"), placed by meaning, never by position.

## Transitions (by mechanism; plan both sides: A's last 6 f and B's first 6 f together)
| Mechanism | When |
|---|---|
| carried-object match | one object (card, dot, word, number) crosses the seam in the same pose and position (±2 %) |
| effect becomes the next scene | A's last action (a burst, a growing disc, a band) fills the frame and IS B's ground |
| morph / container replacement | B is the next state of A; contract A ~9 % (`M.gentleIn`), then replace it outright at full size |
| travel | B is another place in the same world: the camera pans or dives |
| flat dip (4 f) | hide a change of ground in a 4-frame flat dip while the object's motion carries across |
| blur-matched cut | the distance changes: ramp blur on A's last 3–8 f, start B at ≥ that blur, resolve over ~8 f |
| mask / clip wipe through glyphs | a line is replaced: a clip edge sweeps through it in ~5 f, accelerating |
| whip with content change | the subject changes in the same world: 7–8 f whip, cut at peak speed, new content on the same vector |
| scale cut | a different distance on the same thing in one frame; content changes in the same frame |
| occlusion | a rising card or object covers the old content bottom-up (62 % of travel in 4 f) |
| hard cut | a punch, a new task, a contrast; on motion, never on rest; max 2 cold cuts in a voice-led film |

Cut on motion: shots start already moving on frame 0; no crossfades between scenes; no fade to black by default.

## Type
- ≤ 5 words per beat, on the spoken word; one keyword restyled (size, or the accent colour on arrival, then ink). Emphasis by size, then colour, then isolation; weight last.
- Words are small and exact: 2.2–4.5 % of the frame's long side, weight 500–600; many shots have none, and no two neighbours the same place or motion (`references/visual-devices.md`, "Words in the picture"). One big type moment in a film (a word or a hero number at 9–29 %); below 2 % is texture.
- **Act out the ONE key word** once per film: "split" splits, "wider" widens its own tracking, "only the important part" leaves every word but one.
- Kinetic vocabulary to pick from (one per film as a signature, not all): word swap in the same slot, tracking collapse into a lockup, scramble-decode for a code/ID, an accent echo trail on one fast word, keyword at 2–4× the filler size with filler words thin and quiet.
- **How each word arrives**: the line lands word by word out of a short blur (~7 f) while the accent sweeps through it and leaves ink; small supporting words simply cut on (1 frame). No masked rise-from-below. Several things never start on the same frame: a lead, then uneven reactions (0, 4, 9, 15, 22 f).
- **The keyword gets a readable moment**: the camera may move, but it delivers the word (big, square-on, not crowded, held >= 0.45 s), never grazes it.
- No typewriter headlines; type only inside the product's own input, with a hand-written irregular rhythm.
- Numbers: a hero claim counts and lands on a round value; product data lands un-round; a number that is only texture appears complete (no count-up). Two compared quantities share one height and baseline.
- Words in the free zone of their beat; 9:16 safe zone y 240–1600, x 60–1020. Load fonts (kit `fonts.ts`).

## Press, cursor, UI demo
The cursor parks before it acts (0.1 s still); the press squeezes 2–6 f to ~0.75, the target answers 0–1 f later and
brightens; the release is slower (+5 % rebound at most); cut before the release. Never a ripple ring or white flash.
UI is a magnified fragment (1.4–2× camera), one readable object, no browser chrome.

## Performance (weak GPUs)
Blur small layers, not the whole frame, except during camera travel. Few `backdrop-filter`s. Deterministic only:
no `Math.random`, no CSS transitions; seed any noise.
