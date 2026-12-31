# 10 — Advanced motion physics and continuity

Create a 15–20 s 9:16 motion-design sequence about a single steel sphere passing through three environments: a soft fabric surface, a rigid metal track and a weightless suspended space. No voice, no UI and no explanatory cards.

## Required craft
- The same sphere remains visually identifiable across all scenes.
- Its motion must respond differently to each environment; do not use one generic spring for every event.
- Demonstrate one under-damped response, one critically damped settle and one inertial release. The motion laws must be motivated by the depicted forces.
- Show anticipation, impact, follow-through and settle where physically appropriate.
- Preserve velocity continuity across at least one scene handoff.
- Use deterministic frame-based evaluation; no wall-clock timers or random per-frame values.
- Include one controlled camera move that reveals depth without losing the sphere.

## Deliverables
- Rendered preview.
- Source composition and motion parameters.
- Frame/time notes for each motion event.
- Technical report for frame determinism, continuity and clipping.
- Human review of perceived weight, clarity and visual interest.

## Failure conditions
Do not claim a physical simulation if the animation is only an arbitrary easing curve. No uncontrolled oscillation, clipping, popping, shape identity loss or motion that obscures the focal object.
