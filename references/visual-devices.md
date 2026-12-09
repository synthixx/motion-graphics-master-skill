# Visual devices: meaning → picture (the idea bank)

How to use: for each sentence, (1) name its **meaning type** (left column groups), (2) pick the device whose
picture IS that meaning, (3) dress it in this video's world and hero object. Put the device id in the plan's
`Device:` field (plan_check validates ids). Invent a new device when none fits: write it as `custom: <one line>`.
Never pick a device for looks; pick it because the frame alone says the sentence.

Kit names in **bold** are in `assets/kit/mg.tsx`.

## Amount, number, money
| id | Fits | Picture | Build |
|---|---|---|---|
| `counter-on-object` | a number that belongs to a thing | the number counts up INSIDE/ON the hero object (wedge, card, jar) | **Counter** 12–16 f snap, unit smaller |
| `scale-compare` | big vs small, "today it's worth…" | tiny origin object next to a giant one; camera pulls back to reveal the giant | **Camera** zoom 1 → 0.3 over 24 f, blur |
| `stack-grow` | accumulation, growth, many | items drop into a stack/pile that rises; count beside it | stagger 3–5 f, land on **EASE.pop** |
| `ring-fill` | share of a whole, progress, % | ring fills to the value; the share arc lights in the accent | **Ring** + accent arc |
| `split-whole` | ownership, split, parts of one thing | one pie/bar/object splits into labelled parts with gaps | wedges offset along their mid-angle 12–16 px |
| `price-tag` | a price, a sale, "for $X" | a paper tag swings onto the object on a string | pop 12 f + damped swing |
| `receipt` | transaction, total, "got X more" | a receipt prints line by line; total counts; stamp closes it | height keyframes, mono type, stamp pop |
| `bar-race` | ranking, comparison of several numbers | bars grow in order, the subject's bar in accent | 14–20 f each, labels on the bars |

## Time and order
| id | Fits | Picture | Build |
|---|---|---|---|
| `calendar-tick` | a date, "N days later" | a tear-off calendar; the day ticks from A to B, caption "APR 1 → APR 12" | linear ticker (allowed), card 50 % width |
| `timeline-travel` | several dates, history arc | camera travels along a rail; each year is a stop with its object | **Camera** keys per stop, hold ≥ 15 f |
| `era-stamp` | "in 1932…" opening a period | the year is stamped onto the scene's object (not floating) | stamp pop 10 f, multiply blend |
| `clock-sweep` | duration, speed, deadline | a dial sweeps; the object changes as the hand passes | **Ring** linear |

## People, names, roles
| id | Fits | Picture | Build |
|---|---|---|---|
| `leader-labels` | who is who, founders, parts | names on leader lines pointing at parts of the hero object | line draws 10 f then name blur-in on the spoken name |
| `cutout-on-page` | a real person or thing | licensed cut-out photo lying on the world surface with a soft shadow | **Paper**/**Shadow**, camera slides to it |
| `name-card` | introducing one person + role | a card with name + role slides out of the object they relate to | morph from object, 16 f |
| `quote-card` | someone says / believes | the previous object folds/flips into a quote card; attribution lands first | scaleY fold 8 f + unfold 12 f |

## Change, cause, problem
| id | Fits | Picture | Build |
|---|---|---|---|
| `morph-chain` | A becomes B, next state of the same thing | one object changes shape/state instead of cutting (button → menu → card → ✓) | **morphBox** 14–20 f per step |
| `card-flip` | before → after, old → new | the card flips in 3D to its other side | rotateY 0→180, 16 f, **EASE.move** |
| `material-swap` | wood → plastic, paper → digital | same object, its material changes as a light sweep passes | **LightSweep** + crossfade textures |
| `cause-chain` | because, so, therefore | domino / arrow chain: cause hits, effect moves | 10 f per link, hit on the contact frame |
| `stamp-hit` | problem, fear, debt, rejected | stamps/cracks land on the hero object; it shrinks or dims | stamp pop 10 f, object scale 0.95 |
| `pressure-weight` | burden, pressure, risk | a weight presses the object down; it squashes | keys squash 0.9 / 1.04 / 1 |
| `bg-flip` | the turn ("but…", "however…") | light ↔ dark background flips on the turn word | **Field** tone 0↔1, 10–14 f |

## Process, how it works
| id | Fits | Picture | Build |
|---|---|---|---|
| `pipeline-flow` | steps, input → output | items flow along a path through stations, come out changed | items on a path, stagger 4 f |
| `exploded-view` | what it's made of, inside | the object separates into its parts with labels, then closes | parts offset along axes, 18 f |
| `assembly` | building, creating, combining | parts fly in and snap together | **EASE.pop** on the snap frame, tick SFX |
| `line-draw` | design, sketch, writing | a pen stroke draws the thing (logo sketch, signature, plan) | pathLength + dashoffset, 20 f |
| `ui-rebuilt` | software steps, clicks | real UI captured, rebuilt as layers; a cursor clicks; panels morph | real screenshots only, cursor arcs |
| `typewriter-doc` | contract, rule, document | a document's lines type in; the key line highlights | bars grow 4 f stagger, highlight in accent |

## Place and comparison
| id | Fits | Picture | Build |
|---|---|---|---|
| `map-pin` | where, a city/country | real map shape (Natural Earth) draws in; pin drops; camera flies | path draw + pin pop |
| `split-compare` | X vs Y | matched layouts side by side; the difference highlighted | same geometry, accent on the winner |
| `zoom-through` | inside, deeper, "within the…" | camera scales into an element until it becomes the new frame | zoom 1 → 6, blur, new world fades in |
| `text-window` | a word that names a picture | the word's letters are a window showing the thing | CSS mask with the text |

## Hook, list, ending
| id | Fits | Picture | Build |
|---|---|---|---|
| `object-twist` | the hook: surprising claim | the familiar hero object appears, then the twist detail attaches (tag, stamp, crack) | frame 0 already moving; twist on the key word |
| `impossible-pair` | "X started as Y" | X and Y side by side, joined by an arrow/morph | match shapes, morph Y → X |
| `checklist` | list, steps, what you get | items tick on the voice | ticks stagger 5–6 f, path draw |
| `word-slot` | a short phrase with one key noun | words blur in, an icon slot opens between them | **BlurWords** + **InlineSlot** |
| `cta-reward` | comment/subscribe/link line | keyword big + a preview of the reward (checklist, file, card) + avatar | calm, hold ≥ 1 s at the end |

## Real footage (documentary, talking head, product; files must be in media.json)
| id | Fits | Picture | Build |
|---|---|---|---|
| `footage` | the beat is a real event, place or object you can show | a legal clip/photo that shows THIS beat, framed as a card/page/phone or graded into the world | `OffthreadVideo` `trimBefore`, card + shadow |
| `archive-pan` | a real old photo, document, scan | the still lies in the world; the camera pushes to the detail the voice names | **Camera** 1 → 1.3 over the whole line, hold |
| `speaker-punch` | emphasis in talking-head footage | the speaker, continuous; zoom in on the stressed word, back out at the line end; flash punch once per video | `flashPunch` / zoom 1.0 → 1.35 in 4–6 f |
| `caption-in-frame` | the spoken words matter (talking head, quotes) | two-tier caption INSIDE the video frame at chest height: small setup + big punch word in the accent | `DuoCaption`, words pop on their frame, hard out |
| `speaker-pip` | a cutaway while the voice continues | speaker shrinks to a thumbnail; the cutaway (chips, ring, phone, map) fills the frame | box morph 9 f, back at the next turn |
| `hold` | a face, a real quote, the last line | nothing moves; the picture earns the time | `Motion: hold — N f` |

## Choosing well
- Prefer devices that keep the **same hero object** (the slice in the pie → in the contract → in the receipt).
- Long sentence = 2–3 sub-beats, each its own device, chained.
- A sentence with a number nearly always wants `counter-on-object`, `scale-compare` or `ring-fill`, not a floating number.
- If two adjacent sentences want the same device, change the second one's angle (zoom, side, scale) or device.
