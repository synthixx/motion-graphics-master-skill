# Motion language (V13): how a motion-graphics film moves

Read before writing `plan.md` and `Film.tsx`. Learned from ~45 top-rated AI motion prompts, frame sheets of 7 of their films and 12 professional reels
(2026-12-18): what they share, in our own words. Each rule names the gate that checks it.

## 1. Choose linked or episodic continuity
A linked film can carry an object, person, place, colour, sound or visual action from shot to shot. Let it transform, travel or hand off when that makes the story clearer. Do not teleport a carrier if the viewer needs to understand its path.

An episodic film may use independent scenes, hard cuts, contrast, time jumps or separate examples. Give it a unifying thread at the film level—an idea, sound motif, colour logic, typographic system, recurring question or rhythm—but do not invent a physical carrier just to satisfy a rule. A deliberate cut can be stronger than a forced morph. The next shot does not always need to be born from the last shot.

Gate: V2 plans default to linked continuity and require Handoff on every later shot. Use Continuity: episodic — <why these scenes belong together> to opt into independent scenes; each later shot without Handoff must say In: cut — <why this independent scene belongs here>. UI-promo cuts must still be masked at a motion peak.

## 2. The camera serves the subject
The camera may move, hold or stay locked. Move only when it reveals scale, context, a new relationship or an emotional change. A stable camera can be the right choice for testimony, editorial typography, diagrams, still-life and quiet scenes. Avoid a monotonous one-way slide when the film needs spatial discovery; do not add orbits and dives as decoration. When a camera does move, choose the lens and path for the subject, and keep type readable.

The depth_check ui-promo thresholds are specific to short UI promos. For documentaries, calm films, editorial sequences and other genres, use depth measurements as diagnostics and judge the camera against the brief; do not force a minimum camera-movement percentage.

## 3. Give every beat a job; let stillness breathe
A beat may reveal, demonstrate, turn, resolve, invite action—or deliberately hold. Movement is not the same as progress: a drifting camera over an unchanged layout can feel empty, but a quiet hold can build tension, protect reading time or let an emotional result land. There is no universal maximum hold length and no requirement that every musical beat changes the picture.

The ui-promo rhythm profile is calibrated for short, high-information product promos only. Do not apply its 0.7 s hold or still-frame limits to documentaries, editorial films, contemplative pieces or user-directed slow pacing. Use rhythm_check --pace as a note when helpful; it is not a universal pass/fail judgement.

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


## 11. Direct a motion language, not a preset

Before choosing individual curves, describe the film's motion identity in plain language. This is a project-level contract for coherence, not a command to use one easing curve or one transition everywhere.

Record:
- **Emotional intent:** two or three precise qualities the audience should feel. Avoid vague stacks such as "modern, premium, dynamic".
- **Energy arc:** where the film is quiet, builds, peaks, releases and rests. A short film need not use every stage.
- **Motion hierarchy:** Hero (the idea the eye must follow), Support (the elements that clarify or react), Texture (ambient movement that never competes). Some shots should intentionally have no texture.
- **Motion grammar:** the recurring spatial logic, timing vocabulary, material response, camera behaviour and transition logic that make the film feel authored as one piece.
- **Exceptions:** any deliberate break from that grammar, with the story or physical cause that justifies it.

Do not force a single easing family, base duration, stagger interval or transition family across the entire film. A heavy object, a flexible membrane, a word, a camera and a light field do not share the same motion law. Use consistent visual authorship while choosing the curve and timing from the action's cause, weight, emotional intent and reading need. A new curve is allowed when it earns its place.

### Shot direction notes

For each shot, write intent before implementation:
1. Purpose: what changes in the viewer's understanding or feeling?
2. Hero: what is the one focal subject, and what action makes the beat readable?
3. Support: what reacts, follows through, counters or yields?
4. Texture: what remains alive in the environment, if anything?
5. Camera: what spatial fact does the move reveal?
6. Handoff: what visual, spatial, semantic or audio anchor connects to the next shot?
7. Sound: which event deserves a transient, beat or silence?
8. Rest: where does the viewer get time to understand the result?

If the frame has two competing heroes, simplify or choreograph them into separate beats. If everything moves at once, hold an anchor or sequence the actions. If a shot is meant to feel explosive, do not sterilize it to satisfy a calm-motion preset; if it is meant to feel precise, do not add bounce as decoration.

## 12. Learn from references without copying them

Use references to discover a technique, not to outsource the art direction. When the brief needs outside inspiration, study a small set of genuinely different references selected for the specific problem (for example: one for typography, one for material/light, one for camera or choreography).

For every reference:
- Inspect the original moving work at normal speed, not only its thumbnail, prompt, poster or generated description.
- Record the time range and the observable behaviour: what moves, what stays, what changes, how the camera behaves, how the transition works and what the viewer notices.
- Separate **observed** facts from **inferred** implementation. A video rarely proves which shader, renderer, keyframe curve or tool created it.
- Identify one transferable technique and why it serves this film's message.
- Explicitly exclude the source's logo, characters, copy, exact layout, palette and shot sequence unless the user owns or has licensed those assets and explicitly requests their use.

Combine techniques from different references into a new composition anchored in the user's brief, real assets and brand. Do not make a collage of references or reproduce one creator's work with changed colours. If only a still or an unreliable description is available, say so and keep technical claims tentative.

Before accepting a reference-derived technique, ask:
- Does it make the story clearer or the motion more expressive?
- Does it fit the subject's material, scale and emotional intent?
- Can it be recomposed into a distinctly original visual?
- Does it remain legible at the actual delivery size and aspect ratio?
- Does it survive full-speed playback, not just a selected still?

Record the source, timestamp, observation, inference, adopted technique and original transformation in the project's reference notes. A reference prompt is a hypothesis, not a specification and not proof of how the original was built.

### Direction quality gate

A motion-language contract passes only when:
- Every shot has one clear purpose and a readable focal hierarchy.
- Comparable actions feel related, while different physical causes are allowed to move differently.
- The energy arc has contrast; intensity is not held at maximum throughout.
- Stillness and holds are intentional, not automatically treated as defects.
- Reference-derived techniques have traceable observations and have been transformed into original art direction.
- The full encoded film supports the written direction. A polished plan or attractive contact sheet cannot substitute for watching the motion.


## 13. The idea should belong to this subject

A clever transformation is not automatically a strong concept. Before accepting an idea, find the detail that makes this exact subject worth filming.

For a product or brand, inspect its:
- distinctive action or interaction (what it actually does, not the category it belongs to)
- unusual constraint, workflow, material or physical behaviour
- real output or consequence that can be shown on screen
- voice, visual identity and existing assets
- signature shape only when it has meaning beyond a logo pun

For a non-brand film, start from the subject's real mechanism, historical detail, physical property, human consequence or visual structure. Do not force a logo-shaped metaphor onto a story that has no brand.

### The ownership test

Ask three questions before locking the concept:
1. If the logo and brand name were hidden, would the action or visual still communicate the subject's distinctive behaviour?
2. If a direct competitor replaced the brand, would the same idea still fit unchanged? If yes, it may be a category idea rather than a subject-owned idea.
3. Is the concept grounded in a real action, asset or supplied fact, or does it depend on a name pun, first association or decorative symbol?

Treat this as a diagnostic, not a rigid rejection rule. A strong idea can use a logo, a familiar metaphor or a broad visual language, but the subject's real behaviour must do more than decorate it. Never invent a capability, metric, customer, screen or proof to make the idea feel specific.

### Spend emphasis deliberately

Give each beat a job: establish, reveal, demonstrate, turn, resolve or invite action. Decide which one or two moments deserve the strongest scale, camera, sound or material treatment. Supporting beats should make those moments clearer, not compete with them. This is an emphasis budget, not a fixed percentage or a ban on multiple peaks; the story decides the shape.

The generator in scripts/ideas.py supplies possible carriers and handoffs. It is a starting-point tool, not a source of the film's central idea. Reject any deal that could be pasted unchanged into another brand's film. Derive the final concept from the subject, then use the generator only where its mechanics genuinely help.
