# Smart Asset Factory and Provenance

Every visual need takes the cheapest route that serves the shot (the `route` field in `media.json`, in this order):
1. **reuse:** an asset this project or the brand kit already has. Check `public/` and the brand folder first.
2. **code:** typography, charts, diagrams, UI (`ui.tsx`), SVG and abstract objects. Use for exactness and low-resource scenes.
3. **user:** footage, logos, product captures, photos and voice. Preserve identity and source constraints.
4. **licensed:** stock photos/video, icons, music and SFX with documented licence and attribution requirements.
5. **generated:** hero stills, environments, characters or cutouts when a bespoke visual materially improves the story. Prompt from the Visual Bible; keep style consistent; record the tool in `source`.
6. **3d:** only for hero moments requiring volume, reflection, occlusion or camera orbit.

## Decision record (V11)
Each file gets one record, written when it enters `public/`:
`python S/scripts/media.py add public/img/hero.png --license generated --route generated --source "<tool/model>" --used-in S1,S4 --why "no photo of this product exists"`.
`--used-in` takes shot ids from plan.md, and `--why` says why the cheaper routes were not enough. Use `--build "<cmd>"` for a file that a script makes: if it is missing, check only warns and shows the command.
`media.py get` records `route: licensed` itself.
`python S/scripts/media.py check --plan plan.md` FAILs on:
- a `used_in` tag that is not a shot;
- an unknown route;
- a `generated` file without a `source`;
- the licence rules below.
It WARNs on:
- an asset that no shot uses (cut it);
- a manifest entry that has no route.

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
