# Compiled Visual-Plan Renderer

The renderer is the first reusable bridge from the compiled V4 motion timeline to visible Remotion objects. The visual plan still owns semantic meaning, concept choice, art direction, geometry notes, materials, lighting and animation intent. The renderer owns deterministic construction of the supported visual primitives.

## Required object contract

For every object intended to appear in a VisualPlanRenderer composition, add a \`render\` descriptor inside \`design\`:

\`\`\`json
{
  "design": {
    "silhouette": "a thick folded sheet with a lifted corner",
    "construction": "two paper planes, layered edge and a visible crease",
    "materials": ["warm uncoated paper"],
    "surface_details": ["fine fibre grain", "soft crease shadow"],
    "lighting_response": "large softbox from upper-left",
    "depth_layer": "midground",
    "render": {
      "kind": "paper-sheet",
      "width": 520,
      "height": 360,
      "base": "#F1E4D1",
      "accent": "#B96A42",
      "ink": "#27313A",
      "eyebrow": "MANUAL TASK",
      "text": "PAPER TO PROCESS",
      "subtitle": "A tactile folded surface."
    }
  }
}
\`\`\`

The prose design remains important: the descriptor is a concrete renderer recipe, not a replacement for visual thinking. \`width\` and \`height\` are local object dimensions. Position, rotation, scale, opacity, blur and material channels are evaluated from the object's initial state and frame tracks. Camera tracks are evaluated separately. All coordinates and animation values are derived from integer Remotion frame time.

## Supported construction recipes

| \`kind\` | Use it for | Distinctive construction |
|---|---|---|
| \`paper-sheet\` | documents, physical plans, manual tasks | layered sheet edges, paper grain, crease and lifted corner |
| \`glass-panel\` | abstract interfaces and system surfaces | translucent layered glass, rim light, inset reflections and depth |
| \`metallic-orb\` | a singular hero object or energy metaphor | reflective sphere, highlight lobes, orbit ring and contact shadow |
| \`route-line\` | a route, connection or transformation path | SVG path reveal, ink under-stroke, endpoints and restrained glow |
| \`editorial-type\` | a phrase that is itself the visual idea | deliberate type hierarchy, accent rule and controlled reveal |
| \`device-frame\` | generic product/device context | phone or laptop shell, inset screen and authored UI-like regions |
| \`data-bars\` | verified numerical comparisons | baseline, staged bar growth, value labels and category labels |
| \`process-node\` | one focal workflow/system node | dimensional node, outer rings and a clear centre label |
| `image-cutout` | AI-generated, photographed or user-supplied hero assets | transparent local image, frame-based reveal, fit/anchor control and contact shadow |

`editorial-type` needs `text`; `route-line` needs an SVG `path`; `data-bars` needs numeric `values`. Data labels cannot outnumber values. Colours use `#RRGGBB`. `variant` is `phone` or `laptop` for `device-frame`. `image-cutout` requires `src`, a safe relative path inside the Remotion `public/` directory (PNG, JPG, WebP or SVG); remote URLs and parent-directory traversal are rejected. Use transparent cut-outs for isolated heroes, `fit: contain` by default, and `object_position` to set the visual anchor. Set `shadow: false` only when the source already has a convincing contact shadow. `reveal_start_frame` and `reveal_duration_frames` are local to the scene; authored object tracks remain responsible for spatial choreography.

## Entrances (`render.enter`)

Every kind enters the same way unless told otherwise. The default `scale` grows the object from 0.9 to 1 with `M.softLand`, and its opacity is full after 35 % of the reveal. `from` makes the object arrive from where it was born: `"from": { "dx": -300, "dy": 120, "scale": 0.4 }` gives an offset in px and a start scale (default 0.6). `rise` is the old slide-up, and you must opt in to get it. `none` places the object at once. A body that only slides up says "template". Prefer `from` pointing at the parent object, or a `SharedElement` (legacy/guides/continuity.md).

## Runtime

\`\`\`tsx
import {
  VisualPlanRenderer,
  assertRenderableVisualPlan,
} from '../../assets/kit/visual-plan-renderer';

// Validate once before starting the render.
assertRenderableVisualPlan(compiledTimeline);

// Mount in a Remotion composition with project width, height, fps and duration.
<VisualPlanRenderer timeline={compiledTimeline} />
\`\`\`

The renderer fails early when an object has no \`design.render\` descriptor, uses an unknown \`kind\`, or omits a required field. The Python compiler preserves compatibility for state-only plans but emits a warning when a render descriptor is absent. Such a plan is not ready for this visual renderer until every visible object has a supported construction recipe.

## Scene overlap and transition timing

If two authored scene ranges overlap, `VisualPlanRenderer` now composites both scenes with a deterministic opacity crossfade across the overlap. The transition window is the actual shared frame range; no overlap means a hard cut. The blend is frame-derived and repeatable. `transition_out.mechanism` and `continuity` remain creative direction metadata: they do not yet invoke bespoke wipes, object hand-offs, match cuts or geometry morphs automatically. For those transitions, author the connecting object/camera tracks in the scene plan and implement a dedicated renderer/fixture before claiming the mechanism is executable.

## Deliberate limits

The procedural recipes are deterministic CSS/SVG/2.5D constructions; the metallic orb and object transforms use spatial CSS, not a physically based mesh renderer. `image-cutout` composites a supplied local asset; it does not generate the asset, remove its background or prove its licence/identity. The device is a generic illustrative frame, not a replica of a real app or hardware model. The system does not generate arbitrary meshes, articulated characters, cloth/soft-body simulation, shape morphs or semantic visual decisions. Those remain explicit future capabilities and must not be claimed from this renderer.
