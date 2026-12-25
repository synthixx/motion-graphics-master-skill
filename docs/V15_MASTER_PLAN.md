# V15 master plan: from "correct" films to films people watch twice

Status 2026-12-25. Phase 1 and 2 are built and used on one real film (`film/karak`). The later phases are planned, not done.

## 1. Where we stood
The owner's verdict on V1-V14: the results are still not good. The knowledge was there; the pictures were not.

| # | Finding | Evidence |
|---|---|---|
| 1 | The skill already measured 12 of @themilesholden's reels (0 cold cuts, longest hold ~0.3 s) but its films did not show it | `V11_MASTER_PLAN.md` §3 |
| 2 | An agent had to read rules, not make decisions: 36 references (~32,000 words), 21 check scripts, a 26 KB SKILL.md | file counts at v14.1.0 |
| 3 | No step forced exact decisions. Plans said what a shot means, not how big, where, on which beat and along which curve | `plan-format.md` |
| 4 | Real 3D existed only as one test fixture; motion blur was off by default in the engine and 6 samples on marked windows in Remotion | `TRUE_3D_HERO_FIXTURE.md`, `fx.tsx` |
| 5 | Some house rules banned what the reference films do well (air on a world change, holes that open into the next scene, a focus reticle) | `film_lint.py`, `taste.md` |

## 2. What the six reference prompts have in common
The owner supplied six prompts (sketch to motion, focus button, Spotify, subscriptions, Monopoly, Find My). Their text is not stored here. Their method:
one hero that becomes every state; every size, colour and time as a number; events on a beat grid (136-158 BPM where stated); a named curve per move; a list of
bans; true sub-frame motion blur; real 3D when the subject is an object; one sound per event with levels. Two of them describe an existing reference video, so
they read as specs of finished films, corrected after building. That is the lesson: **the prompt is the end of the loop, not the start.**

## 2b. What his public catalogue shows (YouTube channel, 73 Shorts, read 2026-12-25; the videos themselves would not play here)
- Nearly every title is "Sketches into ...": the input is a page of pencil panels, not a paragraph. → `film-spec.md` §1b, sketch route in SKILL.md.
- The subjects are small human moments inside known products (undo send, late for mum, last room in Prague, close your rings), not feature lists. → §1.0.
- The two most viewed on the visible list are 3D places (Paris navigation 4.4K, a walk through Venice 3.7K); most plain UI films sit below 1.5K. One channel, small
  numbers, so a hint and not a law. → phase 3 includes a 3D place.

## 3. The plan
| Phase | What | Done when | Status |
|---|---|---|---|
| 1 Spec | `film-spec.md`, a worked example, `spec_check.py` | a spec that leaves size, place, time, curve or origin open cannot pass | built |
| 2 Engine | `film/`: pure function of time, 1-16 linear-light sub-frames, springs, liquid, type, Blender Cycles plates locked to the 2D layer, recorded sound on contact frames | one film made end to end with it | built |
| 3 Range | three more films of different kinds, each adding only the parts it needed: a phone-UI film (Dynamic Island, sheets, lists), a dense icon/loop film, a 3D place (street or room) | the owner prefers each to the best V14 film, side by side | next |
| 4 Reference match | rebuild 5 s of a reference privately, compare at matching frames, turn each gap into a part or a line in `film-engine.md` | an outsider cannot pick ours from three with certainty | planned |
| 5 Voice | the same quality under a narrator, Urdu and English, 30-60 s | words land within 3 frames, `mix_check` passes | planned |
| 6 Library | materials, models, light set-ups and specs from finished films, tagged by subject | a new film starts from a proven light and hero | planned |

## 4. Rules for this work
1. Picture first. A phase ends with a film, not with a document.
2. Nothing is added to the skill unless a film needed it; for every new rule, look for one to delete.
3. The owner's reaction is the only pass mark. Gates catch freezes, loudness and typos.
4. Learn methods, never copy a paid prompt, a composition, or someone's characters. Real brands only in their owner's work.
5. Light ground, recorded effects, real slow music: the owner's standing taste, and the default.
