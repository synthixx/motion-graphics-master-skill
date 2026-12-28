# Premium Visual Worlds

Choose the least expensive visual technique that fully expresses the idea. Never force 3D into a scene that reads better in 2D.

## Rendering ladder
- **Level 1 — Advanced 2D:** Remotion shapes, typography, SVG, real UI captures, diagrams, masks and material treatments.
- **Level 2 — Cinematic 2.5D:** layered world planes, parallax, camera travel, depth-aware shadows, atmospheric foreground/background and spatial transitions. This is the default premium workhorse.
- **Level 3 — True 3D:** a selected hero object, miniature environment or product reveal. Use only when volume, reflection, occlusion or camera orbit materially improves the story.

## Eight visual systems
| System | Best use | Signature behavior |
|---|---|---|
| Object Theatre | one object embodies the claim | tactile reveal, mechanical transformation, close-up |
| Miniature Worlds | scale, systems, business operations | tiny people/vehicles moving through an oversized environment |
| Cinematic Environments | emotional or historical context | designed ground, motivated light, controlled camera |
| Character Stage | human decisions and reactions | silhouette, gesture, blocking and eyeline |
| Product Theatre | product/service demonstrations | real product mark/UI, hero lighting, precise camera |
| Data Theatre | numbers and comparisons | data physically builds, separates or changes state |
| Process Worlds | workflows and automation | nodes/objects travel through a continuous spatial system |
| Kinetic Editorial | arguments and abstract ideas | type, diagrams, paper, masks and editorial pacing |

## Choreography
A meaningful move has anticipation, primary action, follow-through, secondary motion and a settle. Not every move needs all five, but the hero action should feel designed rather than tweened. Use camera movement to reveal or follow information, not as constant decoration.

## Spatial continuity
- Keep one dominant focal object per beat and no more than two supporting elements unless a deliberate crowd/system shot needs more.
- Carry position, scale, direction, light and material logic across transitions.
- Avoid the same centered-card composition repeated shot after shot.
- Keep camera, subject and screen-space captions in clearly defined coordinate spaces.
- Motion must be deterministic from Remotion frame time; no timers, random values or CSS transitions.

## 3D policy
The repo's Remotion renderer remains the source of truth. If `@remotion/three` is used, its version must match the installed Remotion packages. Keep the 3D scene isolated, test it in the actual render environment and provide a 2D fallback. Do not upgrade Remotion packages blindly. Small-GPU fallback: lower samples, simplify geometry/materials, render only hero shots in 3D, or replace with layered 2.5D.

## The visual bible: write it before the final scene code
It is a per-film design contract, not a reusable theme preset.

### Required decisions
- **Concept:** selected creative route and the central metaphor.
- **Palette:** background, surface, ink, primary accent and optional quiet secondary accent; explain what the accent means.
- **Typography:** display and text families, weights, scale hierarchy and safe-zone behavior.
- **Materials:** e.g. paper, glass, brushed metal, ceramic, fabric, light, stone; use a coherent small set.
- **Lighting:** key direction, fill ratio, rim behavior, shadow softness and atmosphere.
- **Camera:** lens/scale feeling, focal point, travel grammar and when the camera is allowed to hold.
- **Depth:** 2D / 2.5D / selected 3D shots; layer order and parallax rules.
- **Motion personality:** restrained, mechanical, playful, organic, urgent, elegant, etc.; define easing and overshoot limits.
- **Ground:** background kind and texture; light-first by default unless the story or user asks otherwise.
- **Captions:** style, placement and words to hide when the hero visual already communicates them.
- **Transitions:** a small intentional vocabulary; prefer transformations and motivated movement over random wipes.
- **Accessibility:** contrast, minimum text size, safe zones and no meaning conveyed by colour alone.

### Consistency rules
Use one primary accent with a semantic purpose. Two font families maximum in ordinary films; mono is allowed for code/data. Use no more than three principal materials. Every scene should feel like the same film even when its location changes. A theme preset is a starting point; customize at least one meaningful visual choice for the story.

### Styleframe gate
Before building all scenes, create styleframes for the opening, the most important proof/payoff, and the ending. Compare them side-by-side. If they look like three unrelated templates, revise the bible before animation.
