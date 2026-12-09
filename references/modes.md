# Modes and mood: decide them from the input, don't ask

Read the input once, pick ONE mode (hybrids: pick the lead mode, borrow one row from a second), write it in the plan
header as `- Mode:` and the emotional journey as `- Arc:` (3–5 moods for the whole video, e.g. `curious → uneasy →
surprised → sure`). Moods change on **turns in the story**, not on every sentence; a 30 s Short has 2–4 turns.

| Input looks like | Mode | Picture leads with | Shots | Camera / pace | Music | SFX |
|---|---|---|---|---|---|---|
| a topic or script explaining how/why something works | **explainer** | one built world + hero object (V1 default) | 1 shot per idea; long lines split | travel + morphs, holds 15–30 f | light, optional | 4–10 on events |
| a true story with dates, people, places | **documentary** | real archive / photos / maps (`media.py nasa/openverse`), framed, never full-bleed stock | beat-led; hold real images ≥ 2 s | slow push/pan on stills, few cuts | always on, low (`musicBed`) | sparse, location ambience |
| a product, app or offer | **product** | real screenshots / screen recordings, UI states morphing | 1 feature = 1 shot, 2–3 s | snappy, overshoot on UI only | on, rhythmic | UI clicks, whoosh on travel |
| raw talking-head / interview footage | **talking-head** | the speaker (continuous by default) + captions inside the frame + cutaways | cutaway every 2–4 s | zoom in/out on emphasis, flash punch once | on, low | on cutaways + punches |
| podcast / 2+ speakers | **podcast** | the speaker who talks; reaction shots; quote cards | follow the speaker | slow zooms, cut on speaker change | off or very low | almost none |
| a screen recording / tutorial | **tutorial** | the real recording, zoomed to the action; cursor highlights | 1 step = 1 shot | zoom to the click, hold until it's read | off or very low | soft clicks |
| a CTA / ad / promo, < 20 s | **promo** | the offer + one proof; kinetic type allowed | 1–1.5 s shots | fast, beat-synced | on, drives the cut | on beats |
| a music track, no voice (launch film, showreel, teaser) | **music-led** | moves from `moves.md` cut on bars: kinetic type, product, data | 1–2 bars per shot (`--bars`) | every cut and accent on a beat (`beatF(n)`); camera slams ≤ 3 per film, other beats move elements only | the track IS the timeline | few, on accents only |

Music-led setup: `python S/scripts/beats.py music.mp3 -o beats.json --len 30` (gate: `grid_fit` ≥ 0.8; lower = the grid
drifts, pick another track or section), then `python S/scripts/new_project.py <dir> --music music.mp3 --beats beats.json
--len 30 --bars 2`: `L[i]` are bar lines from the track's best steady section, `beatF(n)` = frame of beat n.

Format: 9:16 for Shorts/Reels/TikTok (safe zone y 240–1600), 16:9 for YouTube long-form, 1:1 only if asked.
Long-form (> 90 s): split the script into sequences of 20–60 s, each with its own small world and an `Arc`; the
hero may change between sequences: say it in the first shot of the new sequence (`- In: travel — new sequence: the lab`).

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
