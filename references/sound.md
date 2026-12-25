# Sound: voice first, then few, exact effects

## 1. Voice gate (before planning scenes)
- Use the user's TTS / voice clone / recording (channel file says which). Output `vo.wav` + `words.json`
  (`{"words":[{text,start,end}], "lines":[{text,start,end}]}`; Whisper/forced alignment if the TTS gives no times).
- `python <skill>/scripts/voice_check.py vo.wav --png spec.png` (deps: numpy, soundfile; ffmpeg for the png).
  BURST = pitchless noise burst, CLICK = hard cut, GAP = dead air > 0.9 s. Any issue → re-voice that line before planning:
  scene timing comes from this exact file.
- One bad line: re-voice only that line (new seed) into a sub-folder, copy `scripts/splice_line.py` next to `vo.wav`,
  run `python splice_line.py <line index> <subdir>`: it swaps the line in, fades joins, silences the old cut-off tail,
  shifts all later times. Re-run voice_check.
- **Level the voice before building** (most TTS output is quiet: a Kokoro voice measured −22 LUFS in a V2 benchmark):
  `ffmpeg -i vo.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" vo_n.wav`, keep the original sample rate (`-ar <same>`), replace
  `vo.wav`. `mix_check.py` on the preview catches it if you forget. A leveled voice leaves less headroom: an
  impact SFX at 0.35 on a spoken word pushed true peak to −0.7 dBTP; keep hits that land on speech ≤ 0.22.
  Find a peak: `ffmpeg -i preview.mp4 -af "asetnsamples=4800,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.Peak_level" -f null -`.
- No TTS available: `scripts/est_timing.py` makes a placeholder `words.json`; say so to the user, and re-time when the voice exists.

## 2. Music (on by default for most modes: `modes.md`)
Quiet: −24 to −26 dB under the voice (Remotion `volume` ≈ 0.06–0.09). Pro motion videos are music-led; most cuts get NO effect.
Use the kit's `musicBed(f, words, FPS, TOTAL)` as the volume: low under speech, up in pauses, fades. Where to get a
legal track, and how to record it: `media.md`. Check the real mix on a preview render with `scripts/mix_check.py`
(13 of 13 studied reference reels sit at −14 to −17.5 LUFS; 12 at −14 ± 0.4).

> Film engine (`film-engine.md`): one recorded sound per visible contact, and quiet air (-21 to -28 dB) only when the whole frame changes. The table and the
> whoosh ban below are for voice-led films in the classic pipeline.

## 3. SFX: 4–10 per Short, only on visual events that matter
| Visual event | Sound | Place |
|---|---|---|
| card/object lands, card flips | short low thump ~50 ms | onset 2–3 f before the landing frame |
| click, tick, word highlight, tag lands | dry tick | on the frame (or 1 f before) |
| object travels, camera pushes, card morphs | nothing: travel is silent (owner, 2026-12-18: no whoosh, no push sweep) | the landing gets the sound |
| big reveal / turn | ~0.3 s near-silence, then a hit or soft swell | on the lock frame |
| stamp / impact | stamp/press | 1–2 f before contact |
| CTA | one soft low hit | when the avatar/keyword locks |
Never: whooshes/swooshes/sweeps (`film_lint.py` fails them), marimba/bells as decoration, braams, explosions, long risers; a chime only where a notification arrives. Never two effects on one frame.
Volume 0.15–0.35. If an effect is consciously noticed, it's too loud.
Music-led promos and launch films mostly let one track carry the film and give only 1–3 moments a sound of their own (a beat of silence before the reveal, one signature hit); score every event only in a voice-led explainer, or in a UI reel (`ui-promo`): the measured reference reels give every UI event its own short 2–6 kHz transient over the music (a click per typed character, a click on each press, a pluck when a card lands, a chime when a notification arrives, one confirmation on the end icon). Use recorded sounds, not synthesised imitations. Many identical hits in lockstep fuse into a tone: vary the sample and break the timing by 1–3 f. Over a bass-heavy track keep ONE sub hit; high-pass the other effects (~150 Hz).

## 4. Where sounds come from (pick what the machine has)
- **earshot** (if installed): `earshot make "<what you hear>" -o sfx/x.wav`; if the reply names the wrong kind
  (marimba, synth), use a named design: `--sound tick/soft`, `thump/soft`, `stamp/press`, `page/turn`, `paper/card`,
  `rise/breath --dur 0.9`.
- **Bundled UI set** (CC0, Kenney Interface Sounds; every new project gets it in `public/sfx/ui/`): `type_1..4` (rotate per typed character), `click`, `toggle`, `open` (menu/sheet opens), `land`/`land_2` (card lands), `notify`/`notify_2` (notification arrives), `hero` (end icon). Map in `assets/sfx/ui/LICENSE.txt`.
- `python <skill>/scripts/media.py search openverse audio "<physical event>"` (mostly Freesound CC0, licence recorded),
  the project's own SFX library, or `video-shotcraft`'s `sfx-source.py` if present. Every file goes in media.json.
- Put files in `public/sfx/`; in code: `<Sequence from={frame}><Audio src={staticFile('sfx/x.wav')} volume={0.25}/></Sequence>`.


## 1a. Alignment integrity (generated narration)

For the built-in English Kokoro path, run `python scripts/voice.py script.txt --output vo.wav --words words.json`.
It generates line-by-line narration, aligns it with faster-whisper, checks that the recognized words match
the supplied script, then runs the audio glitch check. The default voice pipeline is English-only
(`am_*` voices); do not imply multilingual TTS support until a language-specific Kokoro pipeline exists.

When a script is supplied to `align.py`, line start/end times come from the actual matched Whisper
word timestamps. Never assign line times by advancing a cursor by the script's word count: ASR can
insert, omit or split words. Exact normalized token matches may inherit the script's capitalization
and punctuation; a different recognized word must remain different so a pronunciation/content error
cannot be silently hidden. Missing script words fail the alignment by default. The optional
`--allow-missing-script-words` flag is for inspecting a partial diagnostic only; lines without
matched words have null times and must not be sent into the storyboard/timing pipeline.

Whisper's word timestamps are retained as measured. Do not snap every word to the loudest RMS sample
nearby: that can move a word start into its vowel or a later syllable. If a future acoustic refinement
is introduced, validate it against labelled speech clips and report its timing error before enabling it.
