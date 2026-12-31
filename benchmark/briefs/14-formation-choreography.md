# 14 — Formation choreography

Create a 10-second motion-design film in which a large population of identical small elements changes from one meaningful formation into another. Invent the visual metaphor; do not default to a logo reveal, particle explosion or generic digital dust.

## Required visual events
- Establish the initial formation as a deliberate graphic composition with a readable silhouette.
- Introduce a single cause that initiates the transformation.
- Let the population travel with a coherent shared motion logic; individual offsets should support the group rather than turn it into noise.
- Arrive at a second meaningful formation and hold long enough to read it.
- Include one close camera pass or depth cue that makes the population's scale legible without losing the overall composition.

## Technical constraints
- Deliver 1920×1080 at 60 fps, exactly 10 seconds.
- Use deterministic seeds and absolute-time transforms; rendering frames out of order must produce identical results.
- Use instancing or an equivalent scalable method where appropriate; report instance count and render cost.
- Check silhouette readability at start, midpoint and final hold.
- No popping, disappearing instances, formation drift, unmotivated spin or frame-rate-dependent motion.

## Review evidence
Provide three formation stills, a full-speed encoded MP4 and a frame-seek determinism check. Record the seed, population count, motion law, and any performance trade-off.

## Success criteria
The transformation reads as one designed event, both formations have intentional negative space, motion has weight and hierarchy, and deterministic output is preserved.
