# The film spec: write the finished film down before you build it

A line like "premium 15 s promo, smooth, modern" leaves every decision to the model's defaults, and defaults look like AI. A spec
removes those decisions: how big, where, which colour, on which beat, along which curve, born from what. Two people building from
the same spec should end up with nearly the same film. The worked example is `film/karak/spec.md` (13.5 s, one page); its film is
`docs/results/karak.mp4`. Copy its shape. A second one, not built yet, for a story in the street: `examples/specs/barish.spec.md`.

## 1. Find the film (before any numbers)
0. **A small human problem inside a thing people know.** Not "our app has reminders" but one person, one object, one pressure: an email sent to the wrong
   person, running late for mum, the last room in the city, a bag that must fit, tea that is ready too soon. The product's feature is the way out. If the story
   works told in one sentence at dinner, it works as a film. Places and objects in real 3D hold people longer than flat UI: use one when the story has one.
1. **One object, one story.** Pick a real thing from the subject (tea, keys, a car, a coin, a button) that can BE every state: the
   drop, the icon, the dial, the cup, the full stop. Write its chain of states first. If a state needs a cut to reach, change it.
2. **Three ideas of different kinds, keep one.** An object's journey; a day compressed; a machine that builds the answer; the thing seen
   from inside; a map that becomes a place. Reject the first association (a rocket for launch, a brain for AI).
3. **One shot people would screenshot.** Make that one real (3D, `plate.py`) and spend half the work there.
4. **Few words.** A hook of 2-5 words in the first second, the name, one line. Everything else is picture.

## 1b. Sketch it
Draw the chain of states as one page of rough line panels, one per shot, plain shapes and the few words, before the spec has numbers. A sketch shows in ten seconds
whether each panel can grow out of the last one. If the user sends a photo of their own pencil sketch, that is the storyboard: keep its panels, order and words,
and ask only about what you cannot read. Your own page: a small canvas or SVG, black line on paper, exported as `storyboard.png`; send it with the story in step 2.

## 2. The header (all required)
| Line | Holds |
|---|---|
| `Length` | seconds · WxH · fps. 12-17 s; 30 fps with true motion blur, 60 for dense UI |
| `Story` | one sentence, no adjectives |
| `Hero` | its short name first, then every state it takes; it is in every shot |
| `Grid` | BPM, beat length, the track, the `from` that puts its drop on the biggest change, which second that is |
| `Look` | each colour as hex with its job, ONE accent, one light and its side, fonts, weights, tracking. Light ground unless asked otherwise |
| `Real` | what is path-traced or photographed, with real dimensions; where logos and photos come from |
| `Never` | this film's bans: name the defaults you feel coming |

## 3. The shots
`### start-end · Name`, no gaps. Each has:
- `From:` what in the last shot this grows out of (same object, same place, same size). It is the most important line in the spec.
- `Picture:` sizes and places in px or % of the frame. The focal thing covers 45-90 % of the width.
- events: `- 0.75 b1 what happens · \`curve\` duration · sound: what`. Something starts at least every two beats; big changes on bars,
  small ones on sixteenths. 2D: a new composition every 0.9-1.5 s. 3D: 4-5 long camera moves, each revealing something new within 2 s. A digit rolling, a shadow arriving and a ring passing all count; a drifting camera does not.

## 4. Curves (the names `film.js` knows)
| Name | Feels like | Use | Length |
|---|---|---|---|
| `start` | struck: a third of the way in one frame, long brake | type rising, flashes | 0.35-0.5 s |
| `drop` | weight: gathers, peaks, brakes longer | things that land, holes that open, dials | 0.3-0.9 s |
| `move` | travel | camera, long paths | 0.6-1.2 s |
| `push` | shoved, coasting; overlap several | lists, scrolls | 0.5-0.7 s |
| `spread` | liquid: fastest as it stops, recoils 10 % | splashes, floods | 0.4-0.6 s |
| `pop` | 117 % in 3 frames, home in 7, no wobble | badges, ticks | 0.3 s |
| `leave` | accelerates out | exits, always | 0.2-0.3 s |
| `spring(hz, damp)` | a body with mass: 1.7-2.6 Hz cards, 3-4 Hz small parts, damp .66-.86 | UI that opens | - |
| gravity | `y0 + ½gt²`, one small rebound | everything that falls | - |

## 5. When there is a reference video
Do not guess it: measure it. `ref_study.py` for the sheet and numbers, `rhythm_check.py` for holds and cuts, then
`ffmpeg -ss <t> -t 1 -i ref.mp4 -vf fps=15,scale=270:-1,tile=5x3 strip.png` for each handoff. Write a spec of what you SEE, with
times. Then keep its grammar (rhythm, how states hand over, how close the camera is) and replace its subject, words, brand and
composition. A spec someone sells or shares under their name stays out of public repos: learn how it is written, write your own.

## 6. Check, show, build
`python S/scripts/spec_check.py spec.md` must PASS. It proves the spec is complete and exact, not that the idea is good: read it once
as a viewer and ask whether you would watch it twice. Then show the user the story, the chain of states and the shot list in their
language, in a few lines, and wait for their yes. After it, the spec wins over every default in this skill.

When the film is finished, correct the spec to match it (times, sizes, what changed while building) and check it with
`--cues cues.json`. That corrected spec is a prompt that reproduces the film: it is a deliverable of its own.
