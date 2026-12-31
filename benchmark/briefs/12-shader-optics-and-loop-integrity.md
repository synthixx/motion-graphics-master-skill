# 12 — Shader optics and loop integrity

Create a 12-second abstract motion-design film about a signal travelling through a transparent optical medium. Do not use UI cards, dashboards, generic particles or a stock neon tunnel. Invent a distinct art direction tied to refraction, interference and the idea of a signal being clarified.

## Required visual events
- Begin with a quiet, legible optical field and one clearly identifiable signal.
- The signal enters a refractive region; distortion must be spatially coherent and preserve a readable focal subject.
- Show one transition from optical noise to a clean signal. The visual cause must be visible, not explained by labels.
- Finish on a calm held composition that can loop seamlessly to the opening.

## Technical constraints
- Deliver 1920×1080 at 60 fps, exactly 12 seconds.
- Use deterministic shader time; no unseeded random values or frame-order-dependent state.
- Test aspect-correct geometry in 16:9 and 9:16 crops.
- Keep alpha correct if any pass is an overlay; test it over light and dark grounds.
- Avoid banding, hot pixels, unstable edges, clipping and focal-text distortion.
- First and last frames must match in image and motion direction; inspect the seam at normal speed.

## Review evidence
Provide stills at 0%, 25%, 50%, 75%, 100%, plus a 2-second seam loop. Record compile status, frame time, output dimensions, shader cost and any visible artifacts. Human review decides whether the optical behaviour communicates the idea; metrics cannot certify taste.

## Success criteria
The signal remains understandable, distortion has a motivated cause, the effect is visually restrained, the loop has no perceptible hitch, and the film has a distinct visual identity rather than a generic shader demo.
