# Motion Physics & Temporal Craft

This guide extends the existing frame-based motion system. It does not replace `motion-spec.ts`, existing moves, Remotion timing or the renderer.

## Choose a motion law from the object's cause

- **Direct / mechanical:** controlled movement with deliberate acceleration and braking. Use for interfaces, machinery, precision instruments and constrained layouts.
- **Damped spring:** overshoot and settle when a real elastic force, impact or responsive interaction is implied. Tune mass, stiffness and damping to the subject's apparent weight.
- **Inertial / ballistic:** preserve momentum after release; use for throws, drifts and camera travel. Deceleration must have a physical or narrative cause.
- **Pendulum / oscillation:** repeated movement around a stable anchor. Use sparingly and with a reason; perpetual oscillation is not a substitute for life.
- **Fluid / organic:** smooth deformation with coherent volume, continuity and delayed secondary response. Avoid unrelated noise on every point.
- **Hand-authored / stepped:** use when performance, typography or graphic rhythm requires exact authored beats rather than physical simulation.

## Damped spring parameters

The additive `assets/kit/spring-motion.ts` evaluator uses an analytic damped harmonic oscillator, evaluated from frame time:

- mass controls inertia;
- stiffness controls restoring force;
- damping controls energy loss;
- initial velocity carries momentum into the motion;
- start frame and FPS make the result deterministic.

Damping ratio determines the response:
- under-damped: overshoot and oscillation decay;
- critically damped: fastest return without oscillation;
- over-damped: slower return without oscillation.

These are not presets. Choose parameters from the intended material, scale, impact and emotional tone. A soft foam object, a heavy metal part and a UI toggle should not share the same spring merely because it looks lively.

## Motion design sequence

For each meaningful action, specify:
1. **Cause:** what starts the movement?
2. **Anticipation:** what prepares the viewer or stores energy?
3. **Primary action:** what changes and in which direction?
4. **Momentum:** what continues after the force or input ends?
5. **Follow-through:** which parts respond later?
6. **Settle:** where does energy dissipate?
7. **Hold:** when does the viewer get time to read?
8. **Handoff:** what carries attention into the next beat?

Do not force all eight stages into every movement. A tiny switch does not need a theatrical anticipation. A major reveal may need a longer hold.

## Temporal hierarchy

- Primary action owns the beat.
- Secondary motion supports it and must not compete with the focal event.
- Typography must remain readable during movement; essential copy may need a stable interval.
- Camera movement should reveal spatial relationships, not simply add activity.
- Sound transients should reinforce meaningful events, not decorate every keyframe.
- A transition should preserve or intentionally break a visual anchor.

## Continuity and quality checks

- Sample motion at fractional and integer frames; no discontinuities at segment boundaries.
- Confirm endpoints, start values and out-of-range behaviour.
- Check velocity continuity where an object passes between tracks or scenes.
- Review overshoot at delivery FPS and at reduced playback size.
- Check that no object clips, intersects unintentionally, changes scale abruptly or violates screen-safe margins.
- Verify deterministic output: the same frame and configuration must return the same value.
- Avoid unbounded springs or arbitrary clamps that hide bad parameter choices.
- Keep the old interpolation path as the default unless the authored motion explicitly requests spring physics.

## Performance and accessibility

Use the simplest motion law that communicates the idea. Respect reduced-motion needs where the project supports them. Avoid rapid repeated flashes, unnecessary camera shake and persistent motion behind dense copy. Physics is a tool for believable timing, not a license to animate everything.

## Learning protocol

When a motion treatment succeeds or fails, record the specific frame/time, object, parameter values, intended cause and observed result in the craft-learning ledger. Compare baseline and candidate on the same brief. Do not generalize a parameter set from one object or one brand to all future work.
