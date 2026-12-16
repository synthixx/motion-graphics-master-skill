# Smart Asset Factory and Provenance

Every visual need chooses one of five routes:
1. **Code-built:** typography, charts, diagrams, UI primitives and abstract objects. Use for exactness and low-resource scenes.
2. **AI-generated:** hero stills, environments, characters or cutouts when a bespoke visual materially improves the story. Prompt from the Visual Bible; keep style consistent.
3. **True 3D:** only for hero moments requiring volume, reflection, occlusion or camera orbit.
4. **User-supplied:** footage, logos, product captures, photos and voice. Preserve identity and source constraints.
5. **Licensed media:** stock photos/video, icons, music and SFX with documented licence and attribution requirements.

## Manifest fields
Every external asset records: `id`, `path_or_url`, `asset_type`, `source`, `creator`, `license_name`, `license_url`, `commercial_use`, `attribution_required`, `modifications_allowed`, `resolution`, `alpha`, `visual_bible_match`, `used_in_shots[]`. Unknown licence fields remain UNKNOWN and block public/commercial delivery until reviewed.

## Intake and processing
- Verify image dimensions, aspect ratio, alpha and colour profile.
- Keep original source immutable; write processed cutouts to a separate directory.
- For green-screen assets, key, despill, inspect edge fringing and preserve a clean source.
- Split character/object cutouts only when the source sheet is suitable; do not invent body parts or logos.
- Keep a consistent light direction and contact shadow after compositing.
- Prefer 2–3 high-value asset sheets over many unrelated generated icons.

## Never ship
Unlicensed music, unverified stock, fabricated product screenshots, fake company logos, invented data, watermarked assets, or a public model-weight mirror whose redistribution terms and size have not been verified.
