# Visual Compilation — meaning → designed scene → executable motion

The Director owns the semantic interpretation and creative choices. visual_compile.py is a compiler and contract checker, not a language model: it must never be described as understanding a sentence. The agent authors the plan; the compiler checks its completeness and converts it into a predictable renderer contract.

## Required order

1. Read the complete script and preserve supplied wording.
2. Build semantic beats by meaning, not by sentence count. Record the beat's literal text, intended meaning, narrative purpose, emotional intent, frame window, entities, actions and meaningful contrasts.
3. Explore genuinely different visual concepts for important beats. Choose one based on meaning, clarity, originality, continuity and actual production feasibility. Record alternatives rejected and why.
4. Create a film-level Visual Bible before scene code: concept, palette and accent meaning, typography hierarchy, material families, lighting, camera language, depth, motion personality, background and transition grammar.
5. Build the scene design, not just the shot description. Specify silhouette, geometry/construction, materials, surface details, lighting response, depth layer, focal hierarchy, supporting objects and negative space.
6. Specify each important object's initial state and property tracks. Keep position, rotation, scale, opacity, blur, material response and shadow behavior on separate tracks when they need independent timing.
7. Choreograph hero movement in meaningful phases: anticipation, primary action, follow-through, secondary motion, settle, hold and/or exit. Do not add every phase mechanically where the action does not need it.
8. Specify camera tracks independently of object tracks. Locking the camera is a valid authored choice; an absent camera decision is not.
9. Map sound events to visual events. A sound must explain or support a physical/UI event, not decorate every entrance.
10. Validate and compile before scene implementation:

\`\`\`bash
python S/scripts/visual_compile.py visual-plan.json --validate
python S/scripts/visual_compile.py visual-plan.json --compile -o motion-timeline.json
\`\`\`

## Contract

- Every meaningful beat must be claimed by at least one timed scene.
- A scene identifies its visual concept and why that concept communicates the beat.
- The focal object must be a declared designed object.
- A scene declares at most two supporting objects by default; intentionally dense system scenes need a reason.
- An object must specify a readable silhouette, its construction, materials, surface details, lighting response and depth layer.
- Every scalar, vector or hex-colour property track has at least two strictly increasing keyframes inside the scene. Vector tracks use two or three finite numeric components; colour tracks use #RRGGBB values. Camera tracks remain independently authored scalar channels.
- Camera motion is a separate track, never implicitly merged into object animation.
- Sound events include a timestamp, type and visual intent.
- Animation is deterministic from integer frame time. No wall-clock timers, CSS transitions, random values or asynchronous state inside a rendered scene.

## What this compiler does not prove

A valid plan is not a beautiful design. It does not prove that generated assets match the plan, that an image depicts the semantic claim, that the render is smooth, or that audio is mixed correctly. Those require actual scene renders, image/frame inspection, motion strips, sound measurements and an independent critic report.
