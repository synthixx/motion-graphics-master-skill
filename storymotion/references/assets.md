# Assets for storymotion

The style lives on premium cut-outs. Order of sources:
1. **The user's own pack**, if they have one: large PNG cut-outs with alpha (2000 px and up). Ask where it is, make a contact sheet
   once and note which file is what. Good heroes: brain, bulb, hourglass, alarm clock, compass, money, eye, rocket, statue,
   megaphone, mask, key, plant, magnifier, dice. App logos in a pack = logos: identification only.
2. `engine/asset_hunter.py search "<thing>" --sources pixabay,pexels,wikimedia,openverse` (photos → prep_cut.py
   cuts them out with rembg isnet-general-use), `icon3d <name>` (Fluent 3D emoji, MIT), `icon <q> --sets mdi` (chip icons).
   Statues / busts / museum objects from Wikimedia & Rijksmuseum (CC0 / PD) fit the genre perfectly.
3. Built-in code devices (no asset): Disc, Ring, Arc, Tracks, Flower, Grid, Barcode, Tape, Spot, Glow.

Always: `python scripts/prep_cut.py <src> public/img/<name>.png [--max 1200] [--hard]` (trim + downscale; --hard drops
baked shadows for sticker/halftone). Log every non-owner asset in the project's credits.json (CC BY → credit line,
CC BY-SA → credit + share-alike note). Never use the reference reels' AI images, footage or music.

Treatments: duotone tint (`tint` + look.tint) for one-colour looks (peach, navy) · natural colour + long shadow for
mono / mint / cream · grayscale for statues and people on mono · sticker + halftone for "memory" objects.
