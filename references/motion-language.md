# Motion language (V13): how a motion-graphics film moves

Read before writing `plan.md` and `Film.tsx`. Learned from ~45 top-rated AI motion prompts, frame sheets of 7 of their films and 12 professional reels
(2026-12-18): what they share, in our own words. Each rule names the gate that checks it.

## 1. The next scene is made from the previous one
One element carries the film and changes shape instead of cutting: a dot becomes a pill, the pill a button, the button
an iris that opens on a photo, the photo shrinks into a grid tile. Text rises out of a mask line; a shape floods the
frame and contracts into the next scene. Nothing fades, blurs in or cuts on a still frame.
A **carrier** (a dot, a ball, a card, a line, the product icon) routed through every scene is one way to hold a film together; a person, a
place, a colour or a sound can do it too (`film-spec.md` §1). Never teleport it: show its path. A `Cut:` is allowed when something carries across it.
Gate: `plan_check` needs `- Handoff: <object> → <object>` on every shot after the first, in every mode.

## 2. The camera serves the subject, in every direction
The camera zooms in until each state fills the frame, pulls back to show context, dives, tilts, orbits, follows the
carrier. Zoom in log space (equal ratios read as equal speed: `scale = a * (b / a) ** t`). A film whose camera only slides
one way (a long scroll, a fall, a fly-over) reads as a scrolling web page, not motion graphics.
Gate: `depth_check` FAILs a flat slide in > 35 % of camera moves, one direction > 20 %, or one glide > 0.75 s
(professional reels: 0-30 %, 0-13 %, ≤ 0.5 s).

## 3. Something happens on every beat
At ~120 BPM a beat is 0.5 s: every beat a state changes (a number ticks, a row lands, a toggle flips, a shape morphs).
No hold over ~1 s, no glide with nothing landing. Moving is not the same as happening: a drifting camera over a still
layout is "dead speed".
Gates: `rhythm_check` (hold ≤ 0.7 s), `depth_check` (longest glide).

## 4. Light, not heavy
One focal object, one or two supporting elements, lots of air, one accent colour, one clean sans. Small UI at real
size inside a big frame, then the camera brings it close. Heavy = every card a thick glass slab with shadows, glows
and particles, many layers at once, slow moves. Spend material (glass, depth, blur) on the hero moment only.
Banned by default: crossfades, long blur-ins (a short one, 0.2-0.3 s, is the house look), glows on UI text, particle bursts, bouncy easing, template look, motion that is
not connected to something already on screen.

## 5. Smooth = 60 fps + springs + blur that follows speed
60 fps by default (`new_project.py`). Landings use closed-form springs with a small overshoot (pure functions of time,
seek-safe; a retargeted value is the sum of one spring per change); a brief squash on impact. Shots enter already
moving (ease-out) and leave accelerating. Fast moves blur along their direction (`FastBlur` windows or `Smear`), slow
ones stay crisp. Leading and trailing edges can ride different springs, so a moving pill stretches.
Gate: `smooth_check` (no 1-frame jumps or freezes).

## 6. The cursor only when it acts
A cursor comes in for the shot where it clicks, drags, types or long-presses, parks 0.1 s, acts, and leaves. Many of the
best films use it once (the opening click) or never; the carrier object guides the eye instead.
Gate: `layout_check` FAILs a cursor visible in > 50 % of the sampled frames.

## 7. Real brands, real marks
Every product or company the voice names shows its real mark: `logo.py <project> <name>` (the user's own file, then the coloured SVGL mark,
then Simple Icons), else `logo.py <project> --site <domain>` (refused when it is a tiny bitmap), else ask the user for the press-kit file.
Never a typed text badge in place of a logo, never an invented product UI labelled with a real name: a known app comes from `film/apps.js`,
the user's own from `film/capture.mjs` or their screenshot.
Gate: `plan_check` FAILs an Assets line that shows a said brand as text.

## 8. Captions are off by default
Motion graphics carry the words in the picture (kinetic type, labels). Burned-in captions only when the user asks;
then `<Captions>` + `release_gate.py --captions`.

## 9. The user's picture first, else direct yourself
If the user describes the picture (shot notes, a look, a reference, "make it dark and neon"), that IS the direction:
follow it word for word and let it override every default in this skill (light palette, carrier, captions off,
cursor rate). Quality gates still run (smooth, layout, fill, depth: never flat); a default-only rule the user
overrode is reported as "user asked", never "fixed" back. Fill only the gaps the prompt leaves open.
With no visual prompt, direct yourself. The best films came from one-line briefs ("show what you can do, go all out"):
research the brand, pick the carrier and the look (`python S/scripts/ideas.py` deals fresh carrier, handoff and camera
chains), write the beat map, render one still per beat, look, then build the full film.

## 10. Approval, real assets, honest checks (lessons from a film the user rejected)
A 30 s film was built from an unapproved storyboard: every scene was a headline plus one small object, the phones and
the founder were CSS shapes, the lower third sat empty, and the gates were tuned until they passed. The user said the
visuals were bad. Never again:
1. **Storyboard first, in writing, approved.** `storyboard.md` has one `## Scene N` per scene: what fills the frame
   (a hero visual, not a headline), the real asset, the camera move, the beat. The user reads it; build after their yes.
2. **Watch before render.** The live preview plays in the Studio with no encode. Only the user's "OK" after watching
   unlocks `engine.py render`. Any edit after that makes the approval stale.
3. **Real things are real.** Real products, logos, people and places come from a real photo, logo file or footage
   (licence recorded) or the user. A CSS rectangle "phone" or capsule "person" is a lookalike: ask instead.
4. **Fill the frame.** One idea per scene, but the hero visual takes about two thirds of the height; text is large.
5. **Gates inform, they do not steer.** Fix the picture, never the parameter that trips a gate. Look at a contact sheet
   of real frames before writing "acceptable"; if it looks weak, say so and redo it.
