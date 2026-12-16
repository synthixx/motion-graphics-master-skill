# Motion Choreography — object-level animation craft

Animation is authored as relationships between physical properties over frame time, not as a list of effects. Each object has an initial state, independently timed property tracks and a choreography intent.

## Property channels

Use separate channels when their motion should not share one curve:

- Transform: x, y, z, rotation_x/y/z, scale_x/y/z.
- Visibility and focus: opacity, blur.
- Material response: roughness, metalness, emissive_intensity.
- Light response: light_intensity.
- Shadow response: shadow_opacity, shadow_blur, shadow_y.
- Camera: x/y/z, rotation_x/y/z, fov, focus_distance, aperture.

The compiler and Remotion evaluator now support scalar, 2D/3D vector and #RRGGBB colour tracks, plus a deterministic cubic Bezier path evaluator in the render kit. These typed channels still need to be used by scene adapters and validated in representative full-scene fixtures. Mesh deformation, masks, articulated rigs and particle systems remain unsupported compiler channels until typed contracts and render fixtures exist.

## Choreography phases

- **Anticipation:** a small counter-move, compression, load shift or pause prepares the main action.
- **Primary action:** the beat's actual transformation or travel.
- **Follow-through:** attached or trailing parts finish after the main body.
- **Secondary motion:** small independent reactions that support material, weight or environment.
- **Settle:** residual movement resolves into the intended pose.
- **Hold:** the viewer gets time to read or feel the result. A hold can still contain subtle material/environmental life.
- **Exit:** movement carries into a transition or clears the composition.

These are vocabulary, not a mandatory seven-part recipe. A simple cursor tap may need only a pause, press, release and state response. A heavy product reveal may need anticipation, travel, follow-through, a light response and a long settle.

## Timing and easing

Choose duration from travel distance, object weight, scale, screen position and narrative urgency. Use smooth in-out for a visible object leaving rest; ease-out for arrival from off-screen; ease-in for accelerating exits; linear only for genuinely constant-rate processes such as progress, rotation or ticker movement. Overshoot is a physical accent, not a default.

Check velocity continuity at hand-offs. A visible object should not appear to jump because an ease-out starts at full velocity from rest. Avoid changing blur at a hard threshold; derive it continuously from velocity where the renderer supports it.

## Camera and object are different actors

Plan camera travel independently. The camera can follow an object, reveal a new plane, move between scales, orbit a hero, or stay locked while the object carries the scene. Do not move the camera merely to make a static scene feel busy. Keep screen-space captions and interface overlays separate from world-space movement.

## Micro-detail hierarchy

Details should explain material or improve readability: bevel catching a key light, paper edge thickness, soft contact shadow, screen reflection shifting with camera angle, a cursor easing into a target, or a second UI state responding after a click. Do not add random particles, glows, bounce or micro-movement without a reason.

## Validation

assets/kit/motion-spec.ts evaluates compiled scalar tracks deterministically. scripts/visual_compile.py validates scene contracts and keyframe ranges. Existing smooth_check.py still validates rendered frame continuity. Passing any one of these is not proof of artistic quality; inspect full-speed motion, not just still frames.
