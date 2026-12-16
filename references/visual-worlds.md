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
