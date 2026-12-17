# Pinned true-3D hero fixture

This fixture is the first isolated WebGL/React Three Fiber render path for the root skill.

## Dependency contract

- Remotion and every `@remotion/*` package: exactly `4.0.550`.
- React / React DOM: `18.2.0`.
- React Three Fiber: `8.17.10`.
- Three.js and its types: `0.172.0`.

Do not update these independently. Change the matrix only with a passing typecheck and real MP4 render.

## Determinism contract

- Animation values are derived from `useCurrentFrame()`.
- Do not animate with R3F `useFrame()`, timers, random values or CSS transitions.
- Keep geometry procedural and low-complexity; no network model loading in the fixture.
- `ThreeCanvas` dimensions are explicit, DPR is 1, and the render uses the existing ANGLE Chromium backend.
- The 2D/2.5D kit remains the default. Use this path only when volume, reflections, occlusion or orbit materially improve the visual idea.

## What this fixture proves

The `ThreeHero` composition exercises a faceted physical hero, metallic wire detail, emissive core, two independent orbit planes, a grounded plinth, lights, shadows and deterministic frame animation. CI typechecks it and renders an H.264 MP4 alongside the existing world fixture.

It does **not** prove that the full visual-plan compiler can yet author arbitrary 3D geometry, materials or rigs. That requires a later typed geometry/material schema and a scene renderer that consumes it.
