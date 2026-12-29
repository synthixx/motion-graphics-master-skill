# T3 "Editorial king" (reference DXtv0xbEcFD, 18.7 s, 360x640, 7 hard cuts, ~2.4 hits/s)
For: creator / editor / founder scripts that want a premium, character-led, magazine look. Hero = a hyper-detailed AI character.

## Look
- Ground: warm cream #FBE9D3 (paper, flat); one dark card (black, soft silver glow) for the emotional beat; ends on black + purple floor glow.
- Palette: cream + copper/orange key colour #E8501C + black/chrome heroes. The orange is also in the heroes' cloth/plume, so hero and type match.
- Micro-furniture (never over the hero): barcode strip top-left, tiny label row at the top ("4K / QUALITY CONTENT IS NOT ALWAYS IN 4K"),
  a 3-line body paragraph at the bottom (~14 px, grey), a crop-handle dashed box with square handles around the hero for its first
  0.5 s (selection-box look), 4-point sparkles.

## Heroes ("king" characters)
Dark, high-detail, black-chrome + copper accent, sculptural lighting: crowned knight in profile (chainmail, rust robe), TV-head
editor in a hoodie, Spartan with red plume + spear + shield on a cloud bank, golden Spartan with axe and red cape on a dark rounded
square, suited figure with a white eye mask (hands steepled), black marble bust with a gold blindfold on clouds.
Common: no background, soft cloud/mist base, strong rim light, ONE colour accent (red/orange/gold), occupies the LOWER 55-65 % of the
frame, cropped by the left or bottom edge, 0.9-1.2 x frame width.
Prompt cue: "cinematic hyper-detailed 3D character, black chrome armour, copper and red accents, dramatic rim light, standing on
soft clouds or a compact cloud-base cutout, isolated on flat chroma green #00B140, no text".

## Motion
- Hero enters from lower-left, scale 0.8 → 1.0, blur 10 → 0, 18-24 f soft landing, then holds with a slow push (+4 %) and a 2-3 px drift.
- Hard cut between cards (no dissolve): one short hit (75-215 ms) at each cut, a longer rise (~500 ms) into the CTA card.
- Cards last 1.6-3.0 s; the dark card is the longest (3.4 s).

## Type
- Setup line: small humanist/geometric sans (Poppins/Inter), ink #1b1b1b, ~5 % of frame height; each WORD fades in from blur on its spoken frame.
- KEY: bold geometric sans caps (Montserrat ExtraBold-like), orange #E8501C, 2.2x the setup, **typed letter by letter** (TYPED_KEY.md),
  then a tiny handwritten italic aside under it ("and suddenly", "everything feels", "the entire story"), grey (Kalam/Caveat-like).
- CTA card: black, white sans + purple (#8B5CF6) key word in quotes, centred low.

## Typing (measured)
"THE TIMELINE" (12 letters) reveals in ~0.4 s ≈ 30 letters/s; the audio shows a burst of high-band ticks at ~35 ms spacing (3.41-3.72 s).
Template default: 14 letters/s (70 ms) for calm reels, 30/s for hype; soft tick -28 dB per letter + a low "land" tick on the last letter.

## Build from the kit
Ground cream · Cut hero (popF 22, idle 1) · Key with `typed` · Line · handle box · hit SFX at each cut.
Honest limit: fonts above are visual candidates, not yet confirmed by a render-and-diff.
