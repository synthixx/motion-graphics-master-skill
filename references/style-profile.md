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
4. Show the user the filled "Always / Never" lines in one message; their corrections go straight into the file.

## Learn by recreating (when a style still looks wrong to the user)
Pick ONE reference and rebuild its edit beat by beat on different, legal footage (same layout, timings, motion
lengths, type scale, SFX placement). Compare your stills to `strip.jpg` side by side; every mismatch you fix is a
rule for the profile. The recreation is a private study exercise; deliver original work, not a copy.

## Keep / Replace (when one reference drives a new video)
Write two lines in the plan header before any shot: `- Keep:` the reference's invariants (section order, camera
path, reveal timing, reading holds, sound sync points) and `- Replace:` what this video changes (subject, copy,
brand, assets, aspect ratio). Copy timing as relations ("the phrase holds 1.2 s after the portal opens"), not as
absolute seconds; longer copy → split or redesign that beat, never shrink the type until it is unreadable. Review
the remake against the reference at matching moments and list every gap you leave. Free measured breakdowns of
~290 brand films (section timing tables, palettes, objects, what stays/what changes) live in the openmotion catalog
(`library/templates/catalog/*/source/motion.md`, Apache-2.0); read one as a starting structure, never as a look to copy.

## Use one
Read the profile before step 3. Its numbers become defaults (shot length, SFX ceiling, loudness target for
`mix_check.py --target`, motion busyness); its art direction fills the plan's `Look/Type/Sound` lines. The script
still decides the pictures: a profile changes HOW things look and move, not WHAT each beat shows.
Update it when the user corrects a video ("too busy", "smaller captions"): one line in Always/Never, dated.
Reset = delete the file; disable = `- Profile: none`.
