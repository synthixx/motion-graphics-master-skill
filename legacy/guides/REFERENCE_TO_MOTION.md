# Reference-to-motion design system

This is a production method, not a mood-board prompt. A reference is studied for its *visual grammar* and then
translated into original scenes for the user's story. Never trace a creator's exact composition, artwork, copy,
character or branded assets.

## 1. Evidence-first reference study

For every supplied reference, preserve the source file and record:
- source ID, duration, frame rate, aspect ratio and provenance/permission;
- shot boundaries and candidate transition frames from \`reference_lab.py\`;
- at least one observation per meaningful shot: timestamp, shot scale, focal subject, composition, depth,
  camera direction, movement type, material, light direction, palette, typography role, transition mechanism,
  sound event and emotional function;
- confidence for each observation: \`observed\`, \`inferred\` or \`unknown\`.

Do not infer camera movement from pixel change alone. Do not label an object as tracked unless its identity is
visually checked across frames. Save annotations beside the reference; keep machine measurements separate from
human/vision interpretation.

## 2. Convert a reference into a reusable grammar

Write principles, not screenshots to clone. A grammar entry must specify:
1. **Composition:** shot scale, focal hierarchy, negative space, silhouette and phone-safe area.
2. **Space:** foreground/midground/background, parallax order, ground plane and environment.
3. **Material:** surface response, edge treatment, texture scale and contact shadow.
4. **Lighting:** key direction, fill, rim, bounce, practical sources and shadow softness.
5. **Camera:** lens impression, framing, travel path, focus target, movement lead and landing.
6. **Choreography:** anticipation → primary action → follow-through → secondary motion → settle/hold/exit.
7. **Typography:** role, hierarchy, line length, placement, entrance and reading hold.
8. **Transition:** what physical object, direction, shape, sound or light carries into the next shot.
9. **Sound:** event-specific transient, texture, perspective, tail and mix relationship.
10. **Timing:** duration in frames at source FPS, normalized duration, ease and rhythm relative to voice.

Store a style profile as measured observations plus a confidence label. Aesthetic adjectives without a visible
implementation are not a usable recipe.

## 3. Sentence-to-scene direction

Do not make one visual per sentence by default. First segment the whole script into story beats:
- claim / question / hook;
- cause and consequence;
- contrast or reversal;
- named entity / real evidence;
- process or mechanism;
- emotional turn;
- proof / payoff;
- breath / transition / CTA.

For each beat, write: literal meaning, subtext, viewer belief before/after, emotional temperature, visual job,
evidence requirements and voice time window. Then explore at least three genuinely different visual mechanisms
for important beats (object theatre, miniature/forced perspective, editorial type, product theatre, diagram,
live-action/B-roll, character action, spatial transformation, kinetic typography). Reject two with reasons.
A visual must perform the meaning, not merely illustrate a noun from the sentence.

Merge adjacent beats into one continuous scene when a transformation can carry the thought forward. Split a
sentence when it contains a real change of action, location, proof or emotional turn. Vary shot duration and
scale according to emphasis; do not force equal-length cards.

## 4. Build the Visual Bible before scene code

Define the central idea, palette and semantic accent, display/body type, material set, lighting logic, camera
grammar, depth system, background/ground, caption policy, transition vocabulary and accessibility rules.
Choose one coherent visual world per film; allow deliberate changes only at story turns.

For each scene, author:
- a single focal object and no more than two supporting objects unless the composition requires a clear reason;
- silhouette, construction, dimensions, surface detail, material response and light interaction;
- position, scale, depth layer, shadow and camera relationship;
- what the hero does, what it causes, and how it settles;
- a screenshot-worthy hero frame and the exact frame/time window;
- a transition plan describing both the outgoing and incoming side.

Prefer original, specific visual metaphors over generic topic associations. A miniature city can explain a market;
an oversized watch can embody time pressure; a head replaced by an editing timeline can show creative overload.
These are options, not defaults.

## 5. Animate with cause and weight

Every visible movement must have a story or physical cause. Author independent object and camera tracks. Use
anticipation only when it improves readability; add follow-through, secondary motion and a deliberate landing.
Identity-bearing objects should arrive from a readable overscale/position rather than grow from zero. Keep
overshoot rare. Use a stillness/breath after the key reveal. The camera should lead the subject and inherit
movement across motivated cuts; do not zoom on every line.

Allocate shot weight 1–3. Weight 3 is scarce (no more than roughly one quarter of shots), and earns a stronger
composition, longer hold and a meaningful sound event. Weight 1 supports; weight 2 explains; weight 3 is the
hook, proof or payoff. If every shot is a climax, none is.

## 6. Asset and sound direction

Use real assets for factual evidence, product UI, logos, maps and identifiable places. Generated assets must be
labelled as illustrative when they could be mistaken for evidence. Maintain asset source, license, generation
method, creator permission and intended use. Keep the user's identity consistent only when the user supplies or
authorizes a reference image.

Sound is designed per visual event, not sprinkled randomly: map impact, movement, reveal, texture, transition
and silence to exact frames. Keep voice intelligible, music subordinate and effects lower than speech. No
unlicensed sound packs or copyrighted music.

## 7. Render, inspect, repair

Run plan validation and deterministic compilation before rendering. Typecheck and render at the final aspect ratio.
Inspect:
- opening frame and first three seconds;
- every scene's hero frame and the frames before/after every cut;
- a full-speed motion strip / MP4, not only a contact sheet;
- voice, music, SFX, sync, loudness and true peak;
- rights/provenance and phone-size readability.

Record observations before scoring. The critic must not edit the render. Repair the three weakest moments, render
again, then re-check the exact new file hash. Two rounds maximum; unresolved defects are reported, not hidden.
Technical validators cannot certify semantic correctness or taste.

## 8. Benchmark against the references without copying

Use identical scripts, aspect ratio, voice, model and effort for baseline and candidate. Compare:
- story comprehension and specificity;
- original visual idea and composition;
- material/light/depth craft;
- motion purpose, timing and continuity;
- sound design and speech clarity;
- viewer retention moments (hook, breath, payoff);
- render stability and local resource use.

Keep versions blind for human review. Do not promote a new workflow because it has more components, more effects or
more verbose prompts. Promote only when it wins on actual rendered films and no required technical/rights gate regresses.

## 9. Honest capability boundary

The reference lab can measure frames and candidate cuts; it cannot infer meaning or guarantee tracking. The
visual-plan compiler checks authored decisions; it does not invent them. The renderer executes supported kinds;
it does not generate photoreal images, arbitrary geometry or character rigs. The agent/Director remains responsible
for semantic design and original scene code. Mark unavailable checks \`NOT_RUN\`.
