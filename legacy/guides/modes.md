# Modes and mood: decide the mode yourself; the brief asks the user

Read the input once, pick ONE mode (hybrids: pick the lead mode, borrow one row from a second), write it in the plan
header as `- Mode:` and the emotional journey as `- Arc:` (3–5 moods for the whole video, e.g. `curious → uneasy →
surprised → sure`). Moods change on **turns in the story**, not on every sentence; a 30 s Short has 2–4 turns.

**Intensity (write it in `System:`, e.g. `smooth · shutter · intensity 3`)**: how much decorative motion the message
can carry. The more trust or clarity the message needs, the less decoration; every effect must serve attention,
emphasis or a transition.
| Intensity | Fits | Allowed | Avoid |
|---|---|---|---|
| 1 restrained | finance, health, corporate, B2B | slow pushes, clean type, generous space | flashes, glitch, shake |
| 2 clarity-first | product/SaaS explainer, tutorial | UI zooms, cursor, focus pulls, subtle SFX | gimmicks, hard flashes |
| 3 medium | documentary, educational story (default) | one world + camera travel, moves as sub-beats, a few hero hits | effects that cover content |
| 4 high | social ad, promo, music-led | kinetic type, punch zooms, beat cuts | slow intros |
| 5 hyper | editing showcase, creator hook reel | a new look per sentence, flashes, whips, SFX on most beats | dead frames > 1.5 s |
The measured "one world" rule (V3) is intensity 3; intensity 5 creator reels may change world every sentence.

| Input looks like | Mode | Picture leads with | Shots | Camera / pace | Music | SFX |
|---|---|---|---|---|---|---|
| a topic or script explaining how/why something works | **explainer** | one built world + hero object (V1 default) | 1 shot per idea; long lines split | travel + morphs, holds 15–30 f | light, optional | 4–10 on events |
| a true story with dates, people, places | **documentary** | real archive / photos / maps (`media.py nasa/openverse`), framed, never full-bleed stock | beat-led; hold real images ≥ 2 s | slow push/pan on stills, few cuts | always on, low (`musicBed`) | sparse, location ambience |
| a product, app or offer | **product** | real screenshots / screen recordings, UI states morphing | 1 feature = 1 shot, 2–3 s | snappy, overshoot on UI only | on, rhythmic | UI clicks and lands (`sfx/ui`); travel silent |
| raw talking-head / interview footage | **talking-head** | the speaker (continuous by default) + captions inside the frame + cutaways | cutaway every 2–4 s | zoom in/out on emphasis, flash punch once | on, low | on cutaways + punches |
| podcast / 2+ speakers | **podcast** | the speaker who talks; reaction shots; quote cards | follow the speaker | slow zooms, cut on speaker change | off or very low | almost none |
| a screen recording / tutorial | **tutorial** | the real recording, zoomed to the action; cursor highlights | 1 step = 1 shot | zoom to the click, hold until it's read | off or very low | soft clicks |
| an app / UI / SaaS feature shown as one continuous take (15–30 s, launch reel, feature demo) | **ui-promo** | real-fidelity UI (`ui.tsx`) where each surface is born from the last (`continuity.md`) | one take; a `Handoff` on every shot | push-in to the active element, pull back; 60 fps; cuts only masked at peak speed | on, rhythmic | typing, taps, lands, notifications (`sfx/ui`); morphs and camera silent |
| a CTA / ad / promo, < 20 s | **promo** | the offer + one proof; kinetic type allowed | 1–1.5 s shots | fast, beat-synced | on, drives the cut | on beats |
| a music track, no voice (launch film, showreel, teaser) | **music-led** | moves from `moves.md` cut on bars: kinetic type, product, data | 1–2 bars per shot (`--bars`) | every cut and accent on a beat (`beatF(n)`); camera slams ≤ 3 per film, other beats move elements only | the track IS the timeline | few, on accents only |

Promo / launch / music-led rhythm (21 launch films measured, huashu-motion, MIT): most cut 10+ times a minute, median
shot 1.2–2.2 s; most have ONE burst of 5–8 cuts inside 5 s at 30–60 % of the length, framed by 1.5–4 s shots; tempo
77–130 BPM (median ~105); a hook inside 3 s. Cutting strictly on every beat all the way through is rare (2 of 11).
Voice-led explainers and documentaries cut far less: they follow the voice, not this table.

## Genre profiles (V11): what a mode switches on
| Profile | fps | Eye gates (step 8) | plan_check | Intensity |
|---|---|---|---|---|
| `ui-promo` | 60 (`new_project.py --profile ui-promo`) | `rhythm_check` + `fill_check --profile ui-promo`; `release_gate --profile ui-promo` | `Handoff` on every shot after the first; cuts only `cut — masked` | 4 |
| `explainer` | 30 | none calibrated yet: judge rhythm and fill by eye on the sheet | the V2 rules | 2–3 |
| `documentary` | 30 | none calibrated yet; holds on real images are allowed | the V2 rules | 1–3 |
Only `ui-promo` has measured numbers (12 professional reels, `docs/V11_MASTER_PLAN.md` §3). Do not hold an explainer or
a documentary to them: their stillness and holds are part of the craft. Add a profile only after measuring references.

Music-led setup: `python S/scripts/beats.py music.mp3 -o beats.json --len 30` (gate: `grid_fit` ≥ 0.8; lower = the grid
drifts, pick another track or section), then `python S/scripts/new_project.py <dir> --music music.mp3 --beats beats.json
--len 30 --bars 2`: `L[i]` are bar lines from the track's best steady section, `beatF(n)` = frame of beat n.
beats.json `sections` (low / mid / high energy runs) shape the film: calm shots on low, the build on mid, the Hero
moment on `peak`.

Format: 9:16 for Shorts/Reels/TikTok (safe zone y 240–1600), 16:9 for YouTube long-form, 1:1 only if asked.
Long-form (> 90 s): split the script into sequences of 20–60 s, each with its own small world and an `Arc`; the
hero may change between sequences: say it in the first shot of the new sequence (`- In: travel — new sequence: the lab`).
Long-form build: make the first 30 s fully (it is the style sample: type size, pace, look), show it, then build the rest. Shared looks, colours and helpers live in one common file all sequences import, so parallel builders never align by copying each other. Each sequence ends on the question the next answers (`references/script.md` §4b).

## Mood → treatment (per beat, only at a turn)
| Mood | Light / colour | Motion | Sound |
|---|---|---|---|
| curious | soft, warm, open space | slow drift, reveal | light pluck, room |
| tension / problem | darker, desaturated, accent red | tighter framing, slower | low drone, bed drops |
| surprise | bg flip, high contrast | one hard punch (flash/zoom), then hold | 0.3 s silence → hit |
| reflection | low contrast, wide | almost still | music thins out |
| resolve / inspire | brighter, accent colour wins | confident travel, settle | music lifts, swell |

## When NOT to animate
A real quote, a real photo, a person's face in an emotional moment, the final line: hold. Stillness is a choice the
plan names (`Motion: hold — nothing moves for 40 f`), and plan_check counts it as motion.
