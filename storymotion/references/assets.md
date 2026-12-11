# Assets for storymotion

The style lives on premium cut-outs. Order of sources:
1. **Owner pack** `D:\jawad zaheer\video assets` (143 images, mostly 2250-3375 px PNG with alpha, "vibe cutter" pack).
   Contact sheets + index: `D:\VideoArchive\refs\storymotion\_owner_assets\sheet0-2.jpg`, `index.txt` (index → file).
   Good heroes: brains 41 `vibe_cutter  (39).png`, 44 `(41)`, bulb-brain 43 `(40)`, hourglasses 28 `vibe_cutter  (2).png`,
   31 `(3)`, 42; alarm clock 52 `(49)`; compasses 53 `(5)`, 69 `vibe_cutter51 (16)`, 80 `(25)`; money 46 `(43)`, 84, 114;
   eyeball 139 `vibe_cutter51 (8)`; rocket astronaut 137 `(72)`; halftone fist 98 `vibe_cutter51 (4)`; megaphone 86 `(3)`;
   masks 38-40; keys 36-37, 103; plant 118 `(57)`; chrome stars 9-13 `(4)/(6)vibe cutter`; flower gobo shapes 2-5
   `(11)/(12)vibe cutter`; barcode 82; phone frames 124, 142; magnifier 73, 138; dice 0, 6-8; 3D chat bubbles 32-35.
   App logos in the pack (CapCut, InShot, VN, Alight Motion, ChatGPT) = logos: identification only.
2. `engine/asset_hunter.py search "<thing>" --sources pixabay,pexels,wikimedia,openverse` (photos → prep_cut.py
   cuts them out with rembg isnet-general-use), `icon3d <name>` (Fluent 3D emoji, MIT), `icon <q> --sets mdi` (chip icons).
   Statues / busts / museum objects from Wikimedia & Rijksmuseum (CC0 / PD) fit the genre perfectly.
3. Built-in code devices (no asset): Disc, Ring, Arc, Tracks, Flower, Grid, Barcode, Tape, Spot, Glow.

Always: `python scripts/prep_cut.py <src> public/img/<name>.png [--max 1200] [--hard]` (trim + downscale; --hard drops
baked shadows for sticker/halftone). Log every non-owner asset in the project's credits.json (CC BY → credit line,
CC BY-SA → credit + share-alike note). Never use the reference reels' AI images, footage or music.

Treatments: duotone tint (`tint` + look.tint) for one-colour looks (peach, navy) · natural colour + long shadow for
mono / mint / cream · grayscale for statues and people on mono · sticker + halftone for "memory" objects.
