# Creative Intelligence Engine

The engine must discover a concept, not choose a template. Generate five concept routes that differ in the *visual metaphor and staging*, not merely their colour palette.

## Route families
1. **Cinematic documentary** — real-world scale, evidence, environments, restrained camera language.
2. **Impossible world** — surreal physical metaphor, scale shifts, impossible but legible transformations.
3. **Object theatre** — one meaningful hero object performs the idea; materials and mechanics carry the story.
4. **Premium 3D production** — selected hero moments with designed geometry, lighting and camera; not a default for every shot.
5. **Editorial visual storytelling** — typography, diagrams, paper, photography and purposeful graphic composition.

## 50 creative blueprints

Before shot design, inspect `references/creative-patterns.json`. It contains 50 distinct visual mechanisms—not 50
prebuilt Remotion components and not a menu to apply mechanically. For each important beat:

1. Shortlist at least three ideas from two or more different families.
2. Choose the mechanism that best explains the meaning without narration.
3. Adapt the object, materials, camera, pacing, sound and transition to this film's Visual Bible.
4. Record `Pattern: <id>` and one sentence explaining why it fits in the shot notes. Use `custom` when a new idea is better.
5. Reject a pattern if it creates a misleading metaphor, unsupported factual implication or repetitive composition.

The `component_hint` is only a starting point. A matching component may be adapted, or the scene may be custom-built.
A custom design is preferred over forcing a poor fit. Avoid using the same pattern in adjacent scenes unless the repetition
is itself the story.

## Score each route (1–10)
- Relevance to the actual topic and audience.
- Distinctiveness from generic AI explainer visuals.
- Immediate clarity without narration.
- Emotional resonance / memorability.
- Production feasibility on the available machine and assets.
- Continuity potential across the whole film.

Use a weighted score: relevance 25%, clarity 20%, distinctiveness 20%, continuity 15%, emotional resonance 10%, feasibility 10%. The highest score is not automatically selected if it creates a misleading visual metaphor or conflicts with the user's brief; document the reason.

## Anti-repetition
Do not reuse the same hero metaphor, opening composition, transition chain or final payoff in consecutive projects when taste memory shows the previous one was rejected. Change the visual idea, not just the theme JSON. Keep a short record of rejected concepts and why.

## Output contract
Write `creative_routes[]`, `selected_route_id`, `route_scores`, and `rejected_routes[]` to the project manifest. Each route must include a one-sentence premise, hero object/world, visual grammar, strongest moment, continuity strategy and feasibility note.
