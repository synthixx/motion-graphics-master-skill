# Style profiles: teach the skill a look from references (reference-based settings, not model training)

Use when the user gives reference videos/images, says "make it like this", or has a channel look to keep.
A profile is a plain file: `STYLE_PROFILE.md` in the user's project or channel folder (several named profiles =
several folders; the plan header names the one used: `- Profile: <path>` or `none`). Keep profiles and references
local and private; never commit someone else's footage.

## Build one (≈ 10 min, mostly looking)
1. Put 2–6 references in a folder the user owns. For each: `python <skill>/scripts/ref_study.py ref.mp4 -o study`
   → `study/<name>/sheet.jpg` (1 frame/s), `strip.jpg` (first 3 s at 10 fps), `numbers.json`, `notes.md`.
2. LOOK at both images of every reference and fill `notes.md` (what you see, with timestamps). For type/layout
   detail, grab full frames: `ffmpeg -ss <t> -i ref.mp4 -frames:v 1 f.png` and measure positions in px.
3. `python <skill>/scripts/ref_study.py --merge study -o STYLE_PROFILE.md` → measured medians + an art-direction
   template. Fill the template from the notes: what repeats across references is the style; what appears once is
   that creator's signature (leave it out).

### Multi-technique extraction (one reference, many lessons)

A reference is NOT one technique. One film can teach typography, camera, lighting, materials, transitions, compositing, sound and story structure at the same time. Build both a shot grammar and a **technique inventory**:

1. After annotating the shots, list every distinct reusable technique seen anywhere in the reference. A technique may span multiple shots or occupy only a few frames; do not force one technique per shot.
2. For each technique record: stable ID, category, short name, start/end time, confidence (observed, inferred, unknown), visible evidence, the underlying motion/design mechanism, an original implementation recipe, and an explicit originality boundary.
3. Separate observation from interpretation. Example: “each glyph rotates around a vertical axis in a staggered sequence” is evidence; “staggering creates a directional reveal” is the mechanism. If the frame does not prove the rig or software, do not claim it.
4. A single moment may carry several technique entries (e.g. 3D typography + camera orbit + rim lighting + per-letter timing + impact sound). Avoid merging them into a vague label such as “cool 3D animation”.
5. The inventory is a library of skills, not a shot template. For a new film, select techniques by narrative purpose and re-design the subject, type, palette, camera path, timing and sound.
6. Validate the profile with `reference_grammar.py`. Technique entries are optional for old profiles, so existing reference studies remain compatible.

4. Show the user the filled "Always / Never" lines in one message; their corrections go straight into the file.

## Shot grammar extension (V4 — required for serious reference matching)

The measured \`ref_study.py\` outputs are useful for cut/colour/motion statistics, but they do not tell you what a shot means, which object is present, or how the camera moves. Do not turn flow vectors into camera/object claims.

1. Keep the original video private. Sample candidate frames with \`reference_lab.py\`; inspect the actual frames and short passages at full speed.
2. Create a JSON annotation using \`schemas/reference-grammar.schema.json\` as the contract and \`examples/reference-profile.example.json\` only as a synthetic format example. For every meaningful shot, record the 13 observations and label the shot \`observed\`, \`inferred\` or \`unknown\`. Unknowns need a note; do not fill gaps with guesses.
3. Validate and export a human-readable grammar:
   \`python <skill>/scripts/reference_grammar.py reference-profile.json --summary-out grammar-summary.json --markdown-out STYLE_GRAMMAR.md\`
4. Read \`STYLE_GRAMMAR.md\` alongside \`STYLE_PROFILE.md\`. The former carries shot-level evidence and confidence; the latter carries measured statistics and the user's approved Always/Never rules. Keep the files separate so measured data is not mistaken for visual interpretation.
5. For a new film, select only the useful principles. Translate the visual grammar into an original shot for the current story; never clone the reference's exact composition, art, copy, character or branded assets.

## Learn by recreating (when a style still looks wrong to the user)
Pick ONE reference and rebuild its edit beat by beat on different, legal footage (same layout, timings, motion
lengths, type scale, SFX placement). Compare your stills to `strip.jpg` side by side; every mismatch you fix is a
rule for the profile. The recreation is a private study exercise; deliver original work, not a copy.

## Keep / Replace (when one reference drives a new video)
Write two lines in the plan header before any shot (for you to follow; no script checks them): `- Keep:` the reference's invariants (section order, camera
path, reveal timing, reading holds, sound sync points) and `- Replace:` what this video changes (subject, copy,
brand, assets, aspect ratio). Copy timing as relations ("the phrase holds 1.2 s after the portal opens"), not as
absolute seconds; longer copy → split or redesign that beat, never shrink the type until it is unreadable. Review
the remake against the reference at matching moments and list every gap you leave.

## Use one
Read the profile before step 3. Its numbers become defaults (shot length, SFX ceiling, loudness target for
`mix_check.py --target`, motion busyness); its art direction fills the plan's `Look/Type/Sound` lines. The script
still decides the pictures: a profile changes HOW things look and move, not WHAT each beat shows.
Update it when the user corrects a video ("too busy", "smaller captions"): one line in Always/Never, dated.
Reset = delete the file; disable = `- Profile: none`.
