# Template `editorial-cream` (reference DXtv0xbEcFD "AURA / timeline", cream print-editorial)
Built + proven 2026-12-13 in EffectCraft: pilot film "The First Computer Virus" (project `projects/2026-12-inventions-first-virus/ec/`).
Kit: `../../kit/ec_kit.jsx` (concatenate `words.js` + `ec_kit.jsx` + `build.example.jsx` -> `all.jsx`, run `step(0..8)`).

## What the reel is (the structure, not the feel)
A cream print sheet that is NEVER still: grid paper sliding diagonally, a grid patch, a barcode flicker, "4K / print" labels, rotated side
text, four crop ticks, two hairlines sliding across, an orange progress hairline growing along the bottom, two big flowers half off the
frame (top-right, bottom-left, slow rotation). On top: ONE card per spoken phrase.

## Card grammar (every card fills all five slots)
| slot | rule |
|---|---|
| setup | Poppins-Medium 50 px (2.6 % of height), ink, typed word by word ON the spoken word (picture 2 f before the voice) |
| KEY | ONE huge word/phrase, Poppins-ExtraBold, orange #E8501C (red #C8372D for danger, green #1E9E57 for good), `keyLine()` auto-fits the width, 130-190 px |
| hero | cut-out 55-90 % of width, contact shadow, enters ~11 f (blur + settle + tail), then keeps drifting; NEVER a full-frame photo |
| motion | a SECOND moving thing besides the hero: transform box that snaps in (8 square handles), hopping bug on an arc, scan sweep, data pulse on a node strip, spinning reel, slash + speed lines, brackets |
| aside | the "slide aside" move: hero grows/slides half off-screen and the text that was above it is re-set BESIDE it (`moveTo`) |
Setup is above, hero in the middle, nothing lives in the bottom 380 px except the persistent progress hairline (UI safe area). Nothing overlaps: key and hero never share pixels.

## Hook (first 3 s) - the most important part, gate = look at stills at 0.15/0.4/0.8/1.2/1.8/2.6 s (>= 4 distinct visible events, frame 0.15 s already shows content); a pixel-diff counter was tried and rejected: the reference reels fail it too
0.0 s barcode + labels + ticks + grid already running; 0.0-0.4 setup words type on the first three words; 0.3 hero fades in blurred;
0.5 transform box snaps in (112 % -> 100 %); 1.0 KEY slams (the word that names the topic); 1.4 hero slides aside + new words type beside it; 2.0 second object peeks.

## Numbers (measured on the reference, see D:\VideoArchive\refs\storymotion\DNA.md)
entry settle 8-12 f (never 16), event every ~2 s (>= 4.8 per 10 s), push-in 2.8 %/s, no still > 0.5 s, cards overlap 12 f with a dissolve + 6 % drift,
bed -21 dB under voice, one sound per arriving element, sfx only where a thing really lands; master -14 LUFS / TP < -1 (STEREO, `loudness_stereo.py`).

## Fonts (installed per user): Poppins Medium/ExtraBold/Bold, PlayfairDisplay-Italic (connector), JetBrainsMono (terminal), Sora.
## Do not: rings/circles behind every object (owner: "asa na kro"), tiny stars/sparkles, voice effects, 16-f entries, a flat empty cream card.
